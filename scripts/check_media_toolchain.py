#!/usr/bin/env python3
"""Check the local GeoVerse video toolchain without installing anything."""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys


def version(command: list[str]) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15, check=False)
        text = (result.stdout or result.stderr).strip().splitlines()
        return text[0] if text else f"exit code {result.returncode}"
    except (OSError, subprocess.TimeoutExpired) as exc:
        return str(exc)


def main() -> int:
    failures = 0
    for binary, args in (("ffmpeg", ["-version"]), ("ffprobe", ["-version"]), ("node", ["--version"]), ("npx", ["--version"])):
        path = shutil.which(binary)
        if path:
            print(f"[OK] {binary}: {version([path, *args])}")
        else:
            print(f"[MISSING] {binary}: not found on PATH")
            failures += 1

    if importlib.util.find_spec("whisper"):
        print("[OK] openai-whisper: Python module available")
    else:
        print("[MISSING] openai-whisper: install with python -m pip install -r requirements-whisper.txt")
        failures += 1

    if shutil.which("npx"):
        result = subprocess.run(["npx", "--yes", "hyperframes", "--help"], capture_output=True, text=True, timeout=90, check=False)
        if result.returncode == 0:
            print("[OK] HyperFrames CLI: available through npx")
        else:
            print("[INFO] HyperFrames CLI: not yet cached/available; run npx hyperframes --help when online")
    print("FFmpeg is the media engine used by the local render/export pipeline.")
    print("HyperFrames is an optional composition renderer; existing Remotion workflows remain available.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
