#!/usr/bin/env python3
"""Create Dari transcript and English-translated SRT subtitles with OpenAI Whisper.

Example:
  python scripts/whisper_transcribe.py voiceover.wav
  python scripts/whisper_transcribe.py voiceover.wav --model small --output-dir out/subtitles
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def stamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def write_srt(segments: list[dict], destination: Path) -> None:
    rows: list[str] = []
    for index, segment in enumerate(segments, start=1):
        text = str(segment.get("text", "")).strip()
        if not text:
            continue
        rows.extend([
            str(index),
            f"{stamp(float(segment['start']))} --> {stamp(float(segment['end']))}",
            text,
            "",
        ])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(rows), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path, help="Dari narration audio file")
    parser.add_argument("--model", default="small", help="Whisper model: tiny, base, small, medium, large")
    parser.add_argument("--language", default="fa", help="Whisper language code; fa is Persian/Dari")
    parser.add_argument("--output-dir", type=Path, default=Path("out/subtitles"))
    parser.add_argument("--no-translate", action="store_true", help="Only create Dari transcript subtitles")
    args = parser.parse_args()

    audio = args.audio.expanduser().resolve()
    if not audio.is_file():
        parser.error(f"Audio file not found: {audio}")
    if not shutil.which("ffmpeg"):
        parser.error("FFmpeg is required and must be available on PATH.")
    try:
        import whisper
    except ImportError:
        print("Install Whisper with: python -m pip install -r requirements-whisper.txt", file=sys.stderr)
        return 2

    args.output_dir.mkdir(parents=True, exist_ok=True)
    stem = audio.stem
    model = whisper.load_model(args.model)

    print("Transcribing Dari audio…", flush=True)
    dari = model.transcribe(str(audio), language=args.language, task="transcribe", verbose=False)
    write_srt(dari.get("segments", []), args.output_dir / f"{stem}.dari.srt")
    (args.output_dir / f"{stem}.dari.txt").write_text(dari.get("text", "").strip() + "\n", encoding="utf-8")

    if not args.no_translate:
        print("Translating Dari speech to English…", flush=True)
        english = model.transcribe(str(audio), language=args.language, task="translate", verbose=False)
        write_srt(english.get("segments", []), args.output_dir / f"{stem}.en.srt")
        (args.output_dir / f"{stem}.en.txt").write_text(english.get("text", "").strip() + "\n", encoding="utf-8")

    print(f"Subtitle files written to: {args.output_dir.resolve()}")
    print("Review names, dates, places and technical terms manually before publishing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
