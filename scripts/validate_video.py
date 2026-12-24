#!/usr/bin/env python3
"""Technical quality gate for GeoVerse documentary MP4 exports."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def probe(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Video file is missing or empty: {path}")
    command = [
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--report", type=Path, default=Path("output/video-qa-report.json"))
    parser.add_argument("--min-duration", type=float, default=60.0)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=float, default=25.0)
    args = parser.parse_args()

    try:
        data = probe(args.video)
        streams = data.get("streams", [])
        video = next((s for s in streams if s.get("codec_type") == "video"), None)
        audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if video is None:
            raise ValueError("No video stream found.")
        if audio is None:
            raise ValueError("No narration/audio stream found.")

        duration = float(data.get("format", {}).get("duration", 0))
        fps_raw = video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1"
        fps = float(Fraction(fps_raw))
        checks = {
            "duration_seconds": round(duration, 3),
            "resolution": f'{video.get("width")}x{video.get("height")}',
            "fps": round(fps, 3),
            "video_codec": video.get("codec_name"),
            "audio_codec": audio.get("codec_name"),
            "has_video": True,
            "has_audio": True,
            "duration_pass": duration >= args.min_duration,
            "resolution_pass": int(video.get("width", 0)) >= args.width and int(video.get("height", 0)) >= args.height,
            "fps_pass": abs(fps - args.fps) <= 0.05,
            "video_codec_pass": video.get("codec_name") == "h264",
            "audio_codec_pass": audio.get("codec_name") == "aac",
        }
        checks["passed"] = all(value for key, value in checks.items() if key.endswith("_pass"))
        report = {
            "file": str(args.video),
            "size_bytes": args.video.stat().st_size,
            "checks": checks,
            "note": "Technical validation only; factual, cartographic, rights, narration and subtitle review still require human approval.",
        }
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if checks["passed"] else 1
    except (OSError, ValueError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"VIDEO_QA_FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
