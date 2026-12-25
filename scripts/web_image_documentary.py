#!/usr/bin/env python3
"""Build a documentary-style video from openly licensed Wikimedia Commons images.

Requires Python 3.10+ and FFmpeg/ffprobe on PATH. Uses only Python stdlib.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "GeoVerseWebDocumentary/1.0 (educational video production; contact: repository owner)"
ALLOWED_LICENSES = (
    "public domain", "cc0", "cc by", "cc-by", "cc by-sa", "cc-by-sa"
)


def request_json(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))


def clean(value: str) -> str:
    return re.sub(r"<[^>]+>", "", html.unescape(value or "")).strip()


def metadata_value(meta: dict, key: str) -> str:
    item = meta.get(key, {})
    return clean(item.get("value", "")) if isinstance(item, dict) else ""


def allowed_license(name: str) -> bool:
    value = (name or "").lower().strip()
    if not value or "noncommercial" in value or "nc" == value:
        return False
    if "no derivatives" in value or "nd" in value:
        return False
    return any(token in value for token in ALLOWED_LICENSES)


def search_images(topic: str, count: int) -> list[dict]:
    data = request_json({
        "action": "query",
        "generator": "search",
        "gsrsearch": topic + " filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit": min(max(count * 3, 20), 50),
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 1920,
        "format": "json",
        "formatversion": 2,
    })
    pages = data.get("query", {}).get("pages", [])
    results = []
    for page in pages:
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        license_name = metadata_value(meta, "LicenseShortName")
        if not allowed_license(license_name):
            continue
        url = info.get("thumburl") or info.get("url")
        if not url:
            continue
        results.append({
            "title": page.get("title", ""),
            "url": url,
            "page": info.get("descriptionurl", ""),
            "author": metadata_value(meta, "Artist") or metadata_value(meta, "Credit"),
            "license": license_name,
            "license_url": metadata_value(meta, "LicenseUrl"),
            "description": metadata_value(meta, "ImageDescription"),
        })
        if len(results) >= count:
            break
    return results


def download(url: str, destination: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as response, destination.open("wb") as out:
        shutil.copyfileobj(response, out)


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", required=True, help="Search topic (English keywords work best)")
    parser.add_argument("--count", type=int, default=12)
    parser.add_argument("--seconds-per-image", type=float, default=5.0)
    parser.add_argument("--output", default="output/geoverse-documentary.mp4")
    parser.add_argument("--voice", help="Optional narration audio (MP3/WAV)")
    parser.add_argument("--subtitles", help="Optional SRT subtitle file")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=int, default=25)
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        print("ERROR: FFmpeg was not found on PATH. Install FFmpeg first.", file=sys.stderr)
        return 2
    if args.count < 2 or args.seconds_per_image <= 0:
        parser.error("--count must be at least 2 and --seconds-per-image must be positive")

    output = Path(args.output).resolve()
    work = output.parent / (output.stem + "_assets")
    frames_dir = work / "images"
    clips_dir = work / "clips"
    frames_dir.mkdir(parents=True, exist_ok=True)
    clips_dir.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)

    print(f"Searching Wikimedia Commons: {args.topic}")
    assets = search_images(args.topic, args.count)
    if len(assets) < 2:
        print("ERROR: Fewer than two suitable openly licensed images were found. Try broader English keywords.", file=sys.stderr)
        return 3

    downloaded = []
    for index, asset in enumerate(assets, 1):
        ext = Path(urllib.parse.urlparse(asset["url"]).path).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"):
            ext = ".jpg"
        path = frames_dir / f"image_{index:03d}{ext}"
        try:
            download(asset["url"], path)
            asset["local_path"] = str(path)
            downloaded.append(asset)
            print(f"[{index}/{len(assets)}] Downloaded {asset['title']}")
        except Exception as exc:
            print(f"Skipped {asset['title']}: {exc}", file=sys.stderr)
        time.sleep(0.15)

    if len(downloaded) < 2:
        print("ERROR: Could not download enough images.", file=sys.stderr)
        return 4

    with (work / "assets.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["title", "author", "license", "license_url", "page", "url", "local_path"])
        writer.writeheader()
        for asset in downloaded:
            writer.writerow({key: asset.get(key, "") for key in writer.fieldnames})

    credits = ["Image credits and licenses — verify each item before publication", ""]
    for i, asset in enumerate(downloaded, 1):
        credits.append(f"{i}. {asset['title']}")
        credits.append(f"   Author/credit: {asset['author'] or 'Not stated in metadata'}")
        credits.append(f"   License: {asset['license']} {asset['license_url']}")
        credits.append(f"   Source: {asset['page']}")
        credits.append("")
    (work / "credits.txt").write_text("\n".join(credits), encoding="utf-8")

    clip_paths = []
    frames_per_clip = max(1, round(args.seconds_per_image * args.fps))
    total_frames = frames_per_clip
    for index, asset in enumerate(downloaded, 1):
        source = Path(asset["local_path"])
        clip = clips_dir / f"clip_{index:03d}.mp4"
        # Slow, alternating Ken Burns motion. Crop/scale to exact 16:9 or requested dimensions.
        zoom_expr = "min(zoom+0.0007,1.08)" if index % 2 else "max(1.08-on/1400,1.0)"
        x_expr = "iw/2-(iw/zoom/2)" if index % 2 else "(iw-iw/zoom)/2"
        y_expr = "ih/2-(ih/zoom/2)"
        vf = (
            f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase,"
            f"crop={args.width}:{args.height},"
            f"zoompan=z='{zoom_expr}':x='{x_expr}':y='{y_expr}':"
            f"d={frames_per_clip}:s={args.width}x{args.height}:fps={args.fps},"
            "format=yuv420p"
        )
        run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-i", str(source), "-vf", vf,
            "-frames:v", str(frames_per_clip), "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            str(clip)
        ])
        clip_paths.append(clip)

    concat_file = work / "concat.txt"
    concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in clip_paths), encoding="utf-8")
    silent_video = work / "silent.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-f", "concat", "-safe", "0", "-i", str(concat_file),
         "-c", "copy", str(silent_video)])

    command = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(silent_video)]
    if args.voice:
        command += ["-i", str(Path(args.voice).resolve())]
    command += ["-map", "0:v:0"]
    if args.voice:
        command += ["-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    else:
        command += ["-an"]
    if args.subtitles:
        subtitle_path = str(Path(args.subtitles).resolve()).replace("\\", "\\\\").replace(":", "\\:")
        command += ["-vf", f"subtitles='{subtitle_path}'"]
        # Re-encode because subtitle filter changes video frames.
        command += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
    else:
        command += ["-c:v", "copy"]
    command += ["-movflags", "+faststart", str(output)]
    run(command)

    print(f"\nDONE: {output}")
    print(f"Downloaded images: {len(downloaded)}")
    print(f"Credits: {work / 'credits.txt'}")
    print("Review image relevance, historical accuracy, licenses and credits before publishing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
