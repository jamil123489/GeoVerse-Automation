#!/usr/bin/env python3
"""Build a short proof-of-concept for the GeoVerse Afghanistan borders documentary.

Uses only animated geographic maps and historical map records. No generic
stock footage or decorative imagery is included. This remains a short preview,
not the finished long-form documentary.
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
    cmd = ["mapcast", "quick", country, "--camera", camera, "--style", "highlight", "--color", "#D7A84B", "-o", str(out)]
    if basemap == "paper":
        cmd += ["--basemap", "paper"]
    run(cmd)
    if not out.exists() or out.stat().st_size < 100_000:
        raise RuntimeError(f"MapCast did not produce expected video: {out}")

def make_still_motion(image: Path, output: Path, seconds: int, label: str):
    """Animate a historical map with a continuous camera move and readable title."""
    safe_label = label.replace(":", " ").replace("'", "")
    vf = (
        "scale=2560:1440:force_original_aspect_ratio=increase,"
        "crop=2560:1440,"
        f"zoompan=z='min(zoom+0.0007,1.12)':d={seconds*25}:s=1920x1080:fps=25,"
        f"drawtext=fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf':text='{safe_label}':fontcolor=white:fontsize=38:"
        "box=1:boxcolor=black@0.68:boxborderw=18:x=70:y=70,"
        "fade=t=in:st=0:d=0.7,fade=t=out:st=" + str(max(0, seconds-0.7)) + ":d=0.7,"
        "format=yuv420p"
    )
    run(["ffmpeg","-y","-loop","1","-i",image,"-vf",vf,"-t",seconds,"-r","25",
         "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
         "-metadata",f"title={label}",output])


def animate_map_clip(source: Path, output: Path, title: str, target_seconds: int = 42):
    """Loop a short MapCast shot into a full-length moving scene with English title."""
    safe_title = title.replace(":", " ").replace("'", "")
    duration = float(target_seconds)
    fade_out = max(0.1, duration - 0.7)
    vf = (
        "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"drawtext=fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf':text='{safe_title}':fontcolor=white:fontsize=38:"
        "box=1:boxcolor=black@0.68:boxborderw=18:x=70:y=70,"
        "fade=t=in:st=0:d=0.7,"
        f"fade=t=out:st={fade_out:.2f}:d=0.7,format=yuv420p"
    )
    run(["ffmpeg","-y","-stream_loop","-1","-i",source,"-vf",vf,"-t",duration,"-an","-r","25",
         "-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",output])


def stitch_map_scenes(scenes: list[Path], output: Path):
    """Join animated map scenes with short cross-dissolves, never a static slideshow."""
    durations = []
    for scene in scenes:
        value = subprocess.check_output([
            "ffprobe","-v","error","-show_entries","format=duration",
            "-of","default=noprint_wrappers=1:nokey=1",str(scene)
        ], text=True).strip()
        durations.append(float(value))
    inputs = []
    for scene in scenes:
        inputs += ["-i", str(scene)]
    graph = []
    previous = "[0:v]"
    elapsed = durations[0]
    for index in range(1, len(scenes)):
        label = f"[mix{index}]"
        offset = max(0.0, elapsed - 0.8)
        graph.append(f"{previous}[{index}:v]xfade=transition=fade:duration=0.8:offset={offset:.3f}{label}")
        previous = label
        elapsed += durations[index] - 0.8
    run(["ffmpeg","-y",*inputs,"-filter_complex",";".join(graph),
         "-map",previous,"-an","-r","25","-c:v","libx264","-preset","medium",
         "-crf","19","-pix_fmt","yuv420p",output])

def main():
    for binary in ("ffmpeg","ffprobe","npx"):
        if not shutil.which(binary):
            raise SystemExit(f"Required program missing: {binary}")

    # Real historical maps: LOC catalogue records; the 1885 sheet explicitly
    # documents the then-current frontier and Russian encroachments.
    loc_map("2021668602", MAPS / "afghanistan-frontier-1885.jpg")
    loc_map("2021668597", MAPS / "afghanistan-neighbours-1890.jpg")

    run(["python", str(ROOT / "video-style-learning" / "render_gis_scene.py"), str(CLIPS / "gis-control-points.mp4")])

    mapcast("Afghanistan", "globe", "satellite", CLIPS / "globe-to-afghanistan.mp4")
    mapcast("Afghanistan", "zoom-in", "paper", CLIPS / "paper-map-zoom.mp4")

    make_still_motion(MAPS / "afghanistan-frontier-1885.jpg", CLIPS / "map-1885.mp4", 42, "AFGHANISTAN FRONTIER | 1885 | LIBRARY OF CONGRESS")
    make_still_motion(MAPS / "afghanistan-neighbours-1890.jpg", CLIPS / "map-1890.mp4", 42, "AFGHANISTAN AND ITS NEIGHBOURS | 1890")

    # Every shot is a moving map; no stock footage or decorative stills.
    map_scenes = [
        (CLIPS/"globe-to-afghanistan.mp4", CLIPS/"scene-globe.mp4", "AFGHANISTAN | THE HEART OF ASIA"),
        (CLIPS/"map-1885.mp4", CLIPS/"scene-1885.mp4", "HISTORICAL FRONTIERS | 1885"),
        (CLIPS/"paper-map-zoom.mp4", CLIPS/"scene-paper.mp4", "A CHANGING REGIONAL MAP"),
        (CLIPS/"map-1890.mp4", CLIPS/"scene-1890.mp4", "AFGHANISTAN AND ITS NEIGHBOURS | 1890"),
        (CLIPS/"gis-control-points.mp4", CLIPS/"scene-gis.mp4", "GIS & SURVEYING | CONTROL POINTS"),
    ]
    for source, target, title in map_scenes:
        animate_map_clip(source, target, title)
    silent = OUT / "visual-cut.mp4"
    stitch_map_scenes([item[1] for item in map_scenes], silent)

    # Persian neural narration via the MIT-licensed Mana Persian Piper model.
    voice = ASSETS / "fa_IR-mana-medium.onnx"
    voice_json = ASSETS / "fa_IR-mana-medium.onnx.json"
    download("https://huggingface.co/MahtaFetrat/Mana-Persian-Piper/resolve/d7ec7b55362a11c2b79907188bd6e71acc19d9b0/fa_IR-mana-medium.onnx", voice)
    download("https://huggingface.co/MahtaFetrat/Mana-Persian-Piper/resolve/main/fa_IR-mana-medium.onnx.json", voice_json)
    text_file = ROOT / "content" / "longform" / "afghanistan-borders" / "voiceover-preview-fa.txt"
    audio = OUT / "narration.wav"
    run(["piper","--model",voice,"--config",voice_json,"--output_file",audio], input=text_file.read_text(encoding="utf-8"), text=True, encoding="utf-8")

    final = OUT / "GeoVerse-Afghanistan-Borders-Preview.mp4"
    subtitles = ROOT / "content" / "longform" / "afghanistan-borders" / "subtitles-en.srt"
    # Keep moving visuals alive for the complete Dari narration; never cut narration to match a short visual cut.
    subtitle_filter = f"subtitles={subtitles}:force_style=FontName=DejaVu Sans,FontSize=22,Outline=2,Shadow=1,MarginV=48,Alignment=2"
    run(["ffmpeg","-y","-i",silent,"-i",audio,"-filter_complex",
         f"[0:v]fps=25,tpad=stop_mode=clone:stop_duration=90,{subtitle_filter},format=yuv420p[v];[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]",
         "-map","[v]","-map","[a]","-shortest","-c:v","libx264","-preset","medium",
         "-crf","20","-c:a","aac","-b:a","192k","-movflags","+faststart",
         "-metadata","title=GeoVerse | Afghanistan Borders | Preview",
         final])
    print(f"PREVIEW_READY={final}")
    print("Review all map dates, narration pronunciation and media attributions before publication.")

if __name__ == "__main__":
    main()
