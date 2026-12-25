#!/usr/bin/env python3
"""Check an MP4 render using ffprobe; does not replace editorial review."""
import argparse, json, shutil, subprocess
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("video",type=Path)
    p.add_argument("--min-seconds",type=float,default=1); p.add_argument("--width",type=int,default=1920)
    a=p.parse_args()
    ffprobe=shutil.which("ffprobe")
    if not ffprobe: raise SystemExit("ffprobe not found. Install FFmpeg and add it to PATH.")
    if not a.video.is_file(): raise SystemExit(f"Video not found: {a.video}")
    cmd=[ffprobe,"-v","error","-show_entries","format=duration:stream=codec_type,codec_name,width,height,r_frame_rate","-of","json",str(a.video)]
    result=subprocess.run(cmd,capture_output=True,text=True)
    if result.returncode: raise SystemExit(result.stderr.strip() or "ffprobe failed")
    info=json.loads(result.stdout); streams=info.get("streams",[])
    video=next((s for s in streams if s.get("codec_type")=="video"),None)
    audio=next((s for s in streams if s.get("codec_type")=="audio"),None)
    duration=float(info.get("format",{}).get("duration",0))
    problems=[]
    if video is None: problems.append("No video stream")
    else:
        if video.get("codec_name")!="h264": problems.append("Video codec is not H.264")
        if int(video.get("width",0))!=a.width: problems.append(f"Width is {video.get('width')}, expected {a.width}")
        if int(video.get("height",0))*16 != int(video.get("width",0))*9: problems.append("Aspect ratio is not 16:9")
    if duration<a.min_seconds: problems.append(f"Duration {duration:.2f}s is below minimum {a.min_seconds}s")
    print(json.dumps({"file":str(a.video),"duration_seconds":duration,"video":video,"audio_present":audio is not None,"checks":"FAILED" if problems else "PASSED","problems":problems},indent=2))
    if problems: raise SystemExit(1)

if __name__=="__main__": main()
