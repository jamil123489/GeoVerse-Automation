#!/usr/bin/env python3
"""Extract a reusable, editable style profile from an authorized reference video."""
from __future__ import annotations
import argparse, json, shutil, subprocess
from pathlib import Path
import cv2
import numpy as np

def probe(path: Path):
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required. Install FFmpeg and ensure ffprobe is on PATH.")
    cmd=["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height,r_frame_rate","-of","json",str(path)]
    data=json.loads(subprocess.check_output(cmd,text=True))
    video=next((s for s in data.get("streams",[]) if s.get("codec_type")=="video"),{})
    duration=float(data.get("format",{}).get("duration",0) or 0)
    return {"duration_seconds":round(duration,2),"width":int(video.get("width",0) or 0),"height":int(video.get("height",0) or 0),"frame_rate":video.get("r_frame_rate","unknown")}

def analyze(path: Path, out: Path, sample_count=12):
    meta=probe(path)
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened(): raise RuntimeError("OpenCV could not open this video.")
    fps=cap.get(cv2.CAP_PROP_FPS) or 0
    total=cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    duration=total/fps if fps else meta["duration_seconds"]
    times=np.linspace(0,max(0,duration-0.1),num=max(1,sample_count))
    thumbs=out/"thumbnails"; thumbs.mkdir(parents=True,exist_ok=True)
    colors=[]; brightness=[]; contrast=[]
    for i,t in enumerate(times):
        cap.set(cv2.CAP_PROP_POS_MSEC,float(t)*1000)
        ok,frame=cap.read()
        if not ok: continue
        small=cv2.resize(frame,(160,90))
        hsv=cv2.cvtColor(small,cv2.COLOR_BGR2HSV)
        colors.append(np.median(cv2.cvtColor(small,cv2.COLOR_BGR2RGB).reshape(-1,3),axis=0).round().astype(int).tolist())
        gray=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
        brightness.append(round(float(np.mean(gray)),1)); contrast.append(round(float(np.std(gray)),1))
        cv2.imwrite(str(thumbs/f"frame_{i+1:02d}.jpg"),frame)
    cap.release()
    profile={
      "profile_name":f"{path.stem} style profile",
      "source_file_name":path.name,
      "technical":meta,
      "measured":{"sampled_frames":len(colors),"median_rgb":np.median(colors,axis=0).round().astype(int).tolist() if colors else None,"mean_brightness":round(float(np.mean(brightness)),1) if brightness else None,"mean_contrast":round(float(np.mean(contrast)),1) if contrast else None},
      "style_estimates":{"aspect_ratio":"9:16" if meta["height"]>meta["width"] else "16:9","target_duration_seconds":round(duration,1),"shot_timing":"manual review required","camera_motion":"manual review required","typography":"manual review required","caption_style":"manual review required","audio_mix":"manual review required"},
      "human_review_required":True,
      "limitations":["Single-video analysis estimates visual properties; it does not train a generative AI model.","Scene cuts, fonts, camera moves, music rights and narrative structure require review."]
    }
    out.mkdir(parents=True,exist_ok=True)
    (out/"style-profile.json").write_text(json.dumps(profile,indent=2),encoding="utf-8")
    return profile

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video",type=Path); p.add_argument("--out",type=Path,default=Path("output/reference-analysis")); p.add_argument("--samples",type=int,default=12)
    a=p.parse_args()
    print(json.dumps(analyze(a.video,a.out,a.samples),indent=2))
