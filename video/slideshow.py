#!/usr/bin/env python3
"""Render a narrated image slideshow with Ken Burns motion and crossfades.

Requires FFmpeg with the zoompan, xfade and (for burned-in captions) subtitles filters.
No Python packages are required.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

FPS = 25
WIDTH = 1920
HEIGHT = 1080
TRANSITION_SECONDS = 0.65


def run(command: list[str]) -> None:
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-5000:] or "FFmpeg command failed")


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True, capture_output=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr or f"Could not inspect {path}")
    return float(result.stdout.strip())


def filter_path(path: Path) -> str:
    # Escape characters significant to FFmpeg's filter-option parser.
    value = str(path.resolve()).replace("\\", "\\\\")
    for char in (":", "'", ",", "[", "]"):
        value = value.replace(char, "\\" + char)
    return value


def load_manifest(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    slides = data.get("slides")
    if not isinstance(slides, list) or not slides:
        raise ValueError("Manifest must contain a non-empty 'slides' array.")
    for index, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict) or not slide.get("image"):
            raise ValueError(f"Slide {index} must contain an image path.")
        duration = float(slide.get("duration", 5))
        if not math.isfinite(duration) or duration <= TRANSITION_SECONDS:
            raise ValueError(f"Slide {index} duration must be greater than {TRANSITION_SECONDS}s.")
        slide["duration"] = duration
        image = (path.parent / slide["image"]).resolve()
        if not image.is_file():
            raise FileNotFoundError(f"Slide {index} image not found: {image}")
        slide["_image"] = image
    for field in ("voiceover", "subtitles"):
        if data.get(field):
            candidate = (path.parent / data[field]).resolve()
            if not candidate.is_file():
                raise FileNotFoundError(f"{field} file not found: {candidate}")
            data[f"_{field}"] = candidate
    return data


def render(manifest_path: Path, output: Path, burn_subtitles: bool = True) -> None:
    data = load_manifest(manifest_path)
    slides = data["slides"]
    output.parent.mkdir(parents=True, exist_ok=True)

    command = ["ffmpeg", "-hide_banner", "-y", "-loglevel", "warning"]
    for slide in slides:
        command += ["-loop", "1", "-framerate", str(FPS), "-t",
                    f'{slide["duration"]:.3f}', "-i", str(slide["_image"])]

    voice_index = None
    if data.get("_voiceover"):
        voice_index = len(slides)
        command += ["-i", str(data["_voiceover"])]

    filters: list[str] = []
    for index, slide in enumerate(slides):
        frames = max(1, round(slide["duration"] * FPS))
        filters.append(
            f"[{index}:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},"
            f"zoompan=z='min(zoom+0.00045,1.08)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},"
            f"setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{index}]"
        )

    if len(slides) == 1:
        video_label = "v0"
        total_duration = slides[0]["duration"]
    else:
        previous = "v0"
        elapsed = slides[0]["duration"]
        for index in range(1, len(slides)):
            next_label = f"xf{index}"
            offset = elapsed - TRANSITION_SECONDS * index
            filters.append(
                f"[{previous}][v{index}]xfade=transition=fade:"
                f"duration={TRANSITION_SECONDS}:offset={offset:.3f}[{next_label}]"
            )
            previous = next_label
            elapsed += slides[index]["duration"]
        video_label = previous
        total_duration = sum(s["duration"] for s in slides) - TRANSITION_SECONDS * (len(slides) - 1)

    if burn_subtitles and data.get("_subtitles"):
        filters.append(
            f"[{video_label}]subtitles=filename='{filter_path(data['_subtitles'])}',"
            f"format=yuv420p[vfinal]"
        )
        video_label = "vfinal"

    command += ["-filter_complex", ";".join(filters), "-map", f"[{video_label}]"]
    if voice_index is not None:
        command += ["-map", f"{voice_index}:a:0", "-c:a", "aac", "-b:a", "192k"]
    else:
        command += ["-an"]

    command += [
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-t", f"{total_duration:.3f}", "-movflags", "+faststart",
        str(output),
    ]
    run(command)

    actual = probe_duration(output)
    if actual < total_duration - 1.0:
        raise RuntimeError(
            f"Rendered video is shorter than the visual timeline "
            f"({actual:.2f}s vs {total_duration:.2f}s). Check narration duration."
        )
    print(f"Rendered: {output} ({actual:.2f}s, {WIDTH}x{HEIGHT}, {FPS} fps)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path, help="JSON slideshow manifest")
    parser.add_argument("--output", required=True, type=Path, help="Output MP4 path")
    parser.add_argument("--no-burn-subtitles", action="store_true",
                        help="Keep subtitles as a separate SRT instead of burning them in")
    args = parser.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        parser.error("FFmpeg and FFprobe must be installed and available on PATH.")
    try:
        render(args.manifest.resolve(), args.output.resolve(),
               burn_subtitles=not args.no_burn_subtitles)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
