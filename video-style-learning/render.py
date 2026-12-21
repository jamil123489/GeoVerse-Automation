#!/usr/bin/env python3
"""Render an original topic video from user-supplied licensed images and a saved profile."""
import argparse, json, shutil, subprocess
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--profile",type=Path,required=True)
    p.add_argument("--images",type=Path,required=True,help="Folder of original or licensed JPG/PNG images")
    p.add_argument("--title",required=True)
    p.add_argument("--output",type=Path,default=Path("output/geoverse-draft.mp4"))
    p.add_argument("--seconds-per-image",type=float,default=4.0)
    a=p.parse_args()
    if not shutil.which("ffmpeg"): raise SystemExit("FFmpeg is required.")
    profile=json.loads(a.profile.read_text(encoding="utf-8"))
    imgs=sorted([x for x in a.images.iterdir() if x.suffix.lower() in {".jpg",".jpeg",".png"}])
    if not imgs: raise SystemExit("Add at least one licensed/original JPG or PNG to the images folder.")
    ratio=profile.get("style_estimates",{}).get("aspect_ratio","9:16")
    size="1080:1920" if ratio=="9:16" else "1920:1080"
    w,h=map(int,size.split(":"))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    # Build a concat list; images are fitted to the learned aspect ratio. Text is intentionally
    # kept in a separate editable overlay rather than copying text from the reference.
    concat=a.output.parent/"_images.txt"
    with concat.open("w",encoding="utf-8") as f:
        for img in imgs:
            safe=str(img.resolve()).replace("'","'\\''")
            f.write(f"file '{safe}'\nduration {a.seconds_per_image}\n")
        safe=str(imgs[-1].resolve()).replace("'","'\\''")
        f.write(f"file '{safe}'\n")
    vf=f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=yuv420p"
    cmd=["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-vf",vf,"-r","30","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart","-metadata",f"title={a.title}",str(a.output)]
    subprocess.run(cmd,check=True)
    print(f"Draft rendered: {a.output}")
    print("Note: this MVP assembles supplied visuals; add reviewed narration, captions and licensed audio in the next production pass.")
if __name__=="__main__": main()
