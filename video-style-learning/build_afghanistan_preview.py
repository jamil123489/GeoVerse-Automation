#!/usr/bin/env python3
"""Build a short proof-of-concept for the GeoVerse Afghanistan borders documentary.

Uses MapCast for animated modern-map/globe shots, LOC historical map scans,
and selected Wikimedia Commons footage with recorded licenses. This is a
preview pipeline, not the finished 15-minute documentary.
"""
from __future__ import annotations
import json, os, shutil, subprocess, urllib.parse, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "afghanistan-borders-preview"
ASSETS = OUT / "assets"
MAPS = OUT / "maps"
CLIPS = OUT / "clips"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)
MAPS.mkdir(parents=True, exist_ok=True)
CLIPS.mkdir(parents=True, exist_ok=True)

def run(cmd, **kwargs):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(list(map(str, cmd)), check=True, **kwargs)

def download(url: str, dest: Path):
    if dest.exists() and dest.stat().st_size > 100_000:
        return dest
    headers = {
        "User-Agent": "GeoVerseDocumentary/1.1 (educational video; https://github.com/jamil123489/GeoVerse-Automation)",
        "Accept": "*/*",
    }
    last_error = None
    for attempt in range(1, 7):
        try:
            r = requests.get(url, timeout=180, headers=headers)
            if r.status_code == 429 or r.status_code >= 500:
                retry_after = r.headers.get("Retry-After")
                delay = min(int(retry_after), 120) if retry_after and retry_after.isdigit() else min(15 * attempt, 90)
                print(f"Media host returned HTTP {r.status_code}; retry {attempt}/6 after {delay}s: {url}", flush=True)
                last_error = requests.HTTPError(f"HTTP {r.status_code} while downloading {url}")
                if attempt < 6:
                    time.sleep(delay)
                    continue
            r.raise_for_status()
            data = r.content
            # Small model sidecar JSON files are valid (the Piper config is ~7 KB).
            # Keep the larger threshold for media/model binaries, and validate JSON
            # structurally instead of rejecting it by byte size.
            min_bytes = 1_000 if dest.suffix.lower() == ".json" else 10_000
            if len(data) < min_bytes:
                raise RuntimeError(f"Downloaded file looks too small: {url} ({len(data)} bytes)")
            if dest.suffix.lower() == ".json":
                try:
                    json.loads(data.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise RuntimeError(f"Downloaded JSON config is invalid: {url}: {exc}") from exc
            dest.write_bytes(data)
            print(f"Downloaded {dest.name}: {len(data):,} bytes", flush=True)
            return dest
        except (requests.RequestException, RuntimeError) as exc:
            last_error = exc
            if attempt == 6:
                break
            delay = min(10 * attempt, 60)
            print(f"Download attempt {attempt}/6 failed ({exc}); retrying in {delay}s", flush=True)
            time.sleep(delay)
    raise RuntimeError(f"Could not download {url} after 6 attempts: {last_error}") from last_error
def loc_map(item_id: str, dest: Path):
    """Download the best usable image rendition from a Library of Congress item.

    LOC's API is heterogeneous: image_url is commonly an array of
    protocol-relative URLs, while resources[].files contains arrays of
    rendition dictionaries. Handle both documented response shapes.
    """
    response = requests.get(
        f"https://www.loc.gov/item/{item_id}/?fo=json",
        timeout=60,
        headers={"User-Agent": "GeoVerseDocumentary/1.0"}
    )
    response.raise_for_status()
    meta = response.json()
    urls = []

    def add_url(value, mime=None, size=0):
        if isinstance(value, str) and value.startswith(("http://", "https://", "//")):
            url = "https:" + value if value.startswith("//") else value
            if any(ext in url.lower() for ext in (".jpg", ".jpeg", ".tif", ".tiff", ".png")):
                urls.append((url, (mime or "").lower(), size or 0))

    # Item-level image_url is normally an array of URLs.
    image_urls = meta.get("image_url") or (meta.get("item") or {}).get("image_url") or []
    if isinstance(image_urls, str):
        image_urls = [image_urls]
    for index, value in enumerate(image_urls):
        add_url(value, "image/jpeg", index)

    # Full-resolution renditions are listed under resources[].files[].
    for resource in meta.get("resources", []) or []:
        if not isinstance(resource, dict):
            continue
        files = resource.get("files", []) or []
        for file_entry in files:
            entries = file_entry if isinstance(file_entry, list) else [file_entry]
            for rendition in entries:
                if not isinstance(rendition, dict):
                    continue
                add_url(
                    rendition.get("url"),
                    rendition.get("mimetype") or rendition.get("mime_type"),
                    rendition.get("size") or rendition.get("filesize") or rendition.get("height") or 0,
                )

    # Some LOC records expose a direct image field on the resource.
    for resource in meta.get("resources", []) or []:
        if isinstance(resource, dict):
            add_url(resource.get("image"), "image/jpeg", 0)

    if not urls:
        raise RuntimeError(
            f"LOC item {item_id} has no downloadable image rendition; "
            f"response keys: {', '.join(sorted(meta.keys()))}"
        )

    # Prefer JPEG/PNG over TIFF for reliable FFmpeg input, then the largest
    # advertised rendition. Fall back to TIFF if no browser-friendly image exists.
    friendly = [entry for entry in urls if entry[1] in ("image/jpeg", "image/png") or
                entry[0].lower().split("?")[0].endswith((".jpg", ".jpeg", ".png"))]
    candidates = friendly or urls
    url = max(candidates, key=lambda entry: entry[2])[0]

    image_response = requests.get(
        url, timeout=180, headers={"User-Agent": "GeoVerseDocumentary/1.0"}
    )
    image_response.raise_for_status()
    data = image_response.content
    if len(data) < 20_000:
        raise RuntimeError(f"LOC image download too small for {item_id}: {url}")
    dest.write_bytes(data)
    print(f"Downloaded LOC map {item_id}: {len(data):,} bytes", flush=True)
    return dest

def mapcast(country: str, camera: str, basemap: str, out: Path):
    cmd = ["npx", "--yes", "mapcast", "quick", country, "--camera", camera, "--style", "highlight", "--color", "#D7A84B", "-o", str(out)]
    if basemap == "paper":
        cmd += ["--basemap", "paper"]
    run(cmd)
    if not out.exists() or out.stat().st_size < 100_000:
        raise RuntimeError(f"MapCast did not produce expected video: {out}")

def make_still_motion(image: Path, output: Path, seconds: int, label: str):
    # Smooth Ken-Burns camera move across the authentic scanned map.
    vf = (
        "scale=2560:1440:force_original_aspect_ratio=increase,"
        "crop=2560:1440,"
        f"zoompan=z='min(zoom+0.0007,1.12)':d={seconds*25}:s=1920x1080:fps=25,"
        "format=yuv420p"
    )
    run(["ffmpeg","-y","-loop","1","-i",image,"-vf",vf,"-t",seconds,"-r","25",
         "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
         "-metadata",f"title={label}",output])

def main():
    for binary in ("ffmpeg","ffprobe","npx"):
        if not shutil.which(binary):
            raise SystemExit(f"Required program missing: {binary}")

    # Real historical maps: LOC catalogue records; the 1885 sheet explicitly
    # documents the then-current frontier and Russian encroachments.
    loc_map("2021668602", MAPS / "afghanistan-frontier-1885.jpg")
    loc_map("2021668597", MAPS / "afghanistan-neighbours-1890.jpg")

    # Publicly licensed moving footage: US National Archives public-domain
    # newsreel; Hindu Kush aerial CC BY 3.0; Wakhan crossing CC0.
    download("https://commons.wikimedia.org/wiki/Special:Redirect/file/Afghanistan.ogv", ASSETS / "afghanistan-1973.ogv")
    download("https://commons.wikimedia.org/wiki/Special:Redirect/file/Aerial_video_of_Hindu_Kush_Range_in_Afghanistan.ogv", ASSETS / "hindu-kush-aerial.ogv")
    download("https://commons.wikimedia.org/wiki/Special:Redirect/file/River_crossing_wakhan.webm", ASSETS / "wakhan-river-crossing.webm")

    mapcast("Afghanistan", "globe", "satellite", CLIPS / "globe-to-afghanistan.mp4")
    mapcast("Afghanistan", "zoom-in", "paper", CLIPS / "paper-map-zoom.mp4")

    make_still_motion(MAPS / "afghanistan-frontier-1885.jpg", CLIPS / "map-1885.mp4", 14, "Afghanistan frontier 1885 - Library of Congress")
    make_still_motion(MAPS / "afghanistan-neighbours-1890.jpg", CLIPS / "map-1890.mp4", 14, "Afghanistan and neighbouring countries - Library of Congress")

    # Convert source footage to a common 1080p/25fps silent format.
    footage = [
        (ASSETS / "afghanistan-1973.ogv", CLIPS / "archive-1973.mp4", 24),
        (ASSETS / "hindu-kush-aerial.ogv", CLIPS / "hindu-kush.mp4", 20),
        (ASSETS / "wakhan-river-crossing.webm", CLIPS / "wakhan.mp4", 18),
    ]
    for src, dst, duration in footage:
        run(["ffmpeg","-y","-i",src,"-t",duration,"-an","-vf",
             "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1",
             "-r","25","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",dst])

    sequence = [
        CLIPS/"globe-to-afghanistan.mp4",
        CLIPS/"hindu-kush.mp4",
        CLIPS/"map-1885.mp4",
        CLIPS/"archive-1973.mp4",
        CLIPS/"paper-map-zoom.mp4",
        CLIPS/"map-1890.mp4",
        CLIPS/"wakhan.mp4",
    ]
    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in sequence), encoding="utf-8")
    silent = OUT / "visual-cut.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",concat,"-c","copy",silent])

    # Persian neural narration via the MIT-licensed Mana Persian Piper model.
    voice = ASSETS / "fa_IR-mana-medium.onnx"
    voice_json = ASSETS / "fa_IR-mana-medium.onnx.json"
    download("https://huggingface.co/MahtaFetrat/Mana-Persian-Piper/resolve/d7ec7b55362a11c2b79907188bd6e71acc19d9b0/fa_IR-mana-medium.onnx", voice)
    download("https://huggingface.co/MahtaFetrat/Mana-Persian-Piper/resolve/main/fa_IR-mana-medium.onnx.json", voice_json)
    text_file = ROOT / "content" / "longform" / "afghanistan-borders" / "voiceover-preview-fa.txt"
    audio = OUT / "narration.wav"
    run(["piper","--model",voice,"--config",voice_json,"--output_file",audio], input=text_file.read_text(encoding="utf-8"), text=True, encoding="utf-8")

    final = OUT / "GeoVerse-Afghanistan-Borders-Preview.mp4"
    # Video is allowed to end after the narration or visual sequence, whichever is longer.
    run(["ffmpeg","-y","-i",silent,"-i",audio,"-filter_complex",
         "[0:v]fps=25,format=yuv420p[v];[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]",
         "-map","[v]","-map","[a]","-shortest","-c:v","libx264","-preset","medium",
         "-crf","20","-c:a","aac","-b:a","192k","-movflags","+faststart",
         "-metadata","title=GeoVerse | تاریخ شکل‌گیری مرزهای افغانستان | پیش‌نمایش",
         final])
    print(f"PREVIEW_READY={final}")
    print("Review all map dates, narration pronunciation and media attributions before publication.")

if __name__ == "__main__":
    main()
