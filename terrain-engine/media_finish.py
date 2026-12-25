#!/usr/bin/env python3
"""Mux optional narration/music and English subtitles into a rendered MP4 using FFmpeg."""
import argparse, shutil, subprocess
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--narration", type=Path)
    p.add_argument("--music", type=Path)
    p.add_argument("--subtitles", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--burn-subtitles", action="store_true")
    a = p.parse_args()
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg not found. Install FFmpeg and add it to PATH.")
    if not a.video.is_file():
        raise SystemExit(f"Input video not found: {a.video}")
    for item in (a.narration, a.music, a.subtitles):
        if item and not item.is_file():
            raise SystemExit(f"Input file not found: {item}")
    if a.burn_subtitles and not a.subtitles:
        p.error("--burn-subtitles requires --subtitles")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-y", "-i", str(a.video)]
    if a.narration:
        cmd += ["-i", str(a.narration)]
    if a.music:
        cmd += ["-i", str(a.music)]
    filters = []
    audio_labels = []
    index = 1
    if a.narration:
        filters.append(f"[{index}:a]aresample=48000,volume=1.0[narr]")
        audio_labels.append("[narr]")
        index += 1
    if a.music:
        filters.append(f"[{index}:a]aresample=48000,volume=0.16[music]")
        audio_labels.append("[music]")
    if len(audio_labels) == 2:
        filters.append("".join(audio_labels) + "amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]")
        audio_map = ["-map", "[aout]"]
    elif len(audio_labels) == 1:
        filters.append(audio_labels[0] + "anull[aout]")
        audio_map = ["-map", "[aout]"]
    else:
        audio_map = ["-map", "0:a?"]
    if a.burn_subtitles:
        subtitle_path = str(a.subtitles.resolve()).replace("\\", "/").replace(":", "\\:")
        filters.append(f"[0:v]subtitles='{subtitle_path}'[vout]")
        video_map = ["-map", "[vout]"]
    else:
        video_map = ["-map", "0:v"]
    if filters:
        cmd += ["-filter_complex", ";".join(filters)]
    cmd += video_map + audio_map + ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(a.out)]
    subprocess.run(cmd, check=True)
    print(f"Finished media: {a.out}")


if __name__ == "__main__":
    main()
