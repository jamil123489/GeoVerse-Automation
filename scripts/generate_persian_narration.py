#!/usr/bin/env python3
"""Generate Persian narration WAV chunks with a locally installed Piper voice.

This is neural text-to-speech, not a human recording. Listen to the sample and
review pronunciation before using it in a published documentary.
"""
from __future__ import annotations
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def clean_markdown(text: str) -> str:
    """Keep narration paragraphs; discard Markdown headings, tables and editorial notes."""
    kept = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("|"):
            continue
        if re.fullmatch(r"[-| :]+", stripped):
            continue
        if stripped.startswith("**لحن:**") or stripped.startswith("**یادداشت:**"):
            continue
        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        kept.append(line)
    return "\n\n".join(kept)


def split_text(text: str, max_chars: int = 450) -> list[str]:
    text = clean_markdown(text)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    for paragraph in paragraphs:
        sentences = re.split(r"(?<=[.!؟؛])\s+", paragraph)
        current = ""
        for sentence in sentences:
            if len(current) + len(sentence) + 1 <= max_chars:
                current = (current + " " + sentence).strip()
            else:
                if current:
                    chunks.append(current)
                current = sentence
        if current:
            chunks.append(current)
    return chunks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True, help="Persian UTF-8 narration text")
    parser.add_argument("--model", type=Path, required=True, help="Piper .onnx voice model")
    parser.add_argument("--output", type=Path, default=Path("output/afghanistan-narration.wav"))
    parser.add_argument("--piper", default="piper", help="Piper executable or command name")
    parser.add_argument("--max-chars", type=int, default=450)
    args = parser.parse_args()

    if not shutil.which(args.piper):
        raise SystemExit("Piper CLI not found. Install with: pip install piper-tts")
    if not args.input.is_file() or not args.model.is_file():
        raise SystemExit("Input text or voice model file does not exist.")

    text = args.input.read_text(encoding="utf-8")
    chunks = split_text(text, args.max_chars)
    if not chunks:
        raise SystemExit("No narration text found.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="geoverse-tts-") as temp_dir:
        temp = Path(temp_dir)
        wavs = []
        for index, chunk in enumerate(chunks, 1):
            wav = temp / f"part-{index:03d}.wav"
            subprocess.run(
                [args.piper, "--model", str(args.model), "--output_file", str(wav)],
                input=chunk,
                text=True,
                encoding="utf-8",
                check=True,
            )
            wavs.append(wav)

        concat = temp / "concat.txt"
        concat.write_text(
            "".join(f"file '{wav.as_posix()}'\n" for wav in wavs),
            encoding="utf-8",
        )
        if not shutil.which("ffmpeg"):
            raise SystemExit("FFmpeg not found. Install FFmpeg and add it to PATH.")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c:a", "pcm_s16le", str(args.output)],
            check=True,
        )

    print(f"Narration generated: {args.output}")
    print("Listen to the complete file and correct names, pauses and pronunciation before publishing.")


if __name__ == "__main__":
    main()
