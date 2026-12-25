#!/usr/bin/env python3
"""Validate an episode JSON and generate SRT, source manifest and production notes."""
import argparse, json, re
from pathlib import Path

def stamp(seconds):
    ms=round(float(seconds)*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path); p.add_argument("--out",type=Path,default=Path("output/episode"))
    a=p.parse_args()
    data=json.loads(a.project.read_text(encoding="utf-8"))
    ep=data.get("episode",{}); scenes=data.get("scenes",[]); assets=data.get("assets",{})
    errors=[]
    if not ep.get("id") or not ep.get("title_en"): errors.append("episode.id and episode.title_en are required")
    if not scenes: errors.append("At least one scene is required")
    ids=set(); total=0; srt=[]
    for i,sc in enumerate(scenes,1):
        sid=sc.get("id",f"S{i:02}")
        if sid in ids: errors.append(f"Duplicate scene id: {sid}")
        ids.add(sid)
        dur=sc.get("duration")
        if not isinstance(dur,(int,float)) or dur<=0: errors.append(f"{sid}: duration must be positive"); continue
        start=total; total+=dur
        if not sc.get("visual"): errors.append(f"{sid}: visual description missing")
        if not sc.get("narration_fa"): errors.append(f"{sid}: Dari narration missing")
        if not sc.get("subtitle_en"): errors.append(f"{sid}: English subtitle missing")
        srt.extend([str(i),f"{stamp(start)} --> {stamp(total)}",sc.get("subtitle_en",""),""])
    if errors:
        raise SystemExit("EPISODE VALIDATION FAILED:\n- "+"\n- ".join(errors))
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"subtitles-en.srt").write_text("\n".join(srt),encoding="utf-8")
    manifest={"episode_id":ep.get("id"),"title":ep.get("title_en"),"duration_seconds":total,
      "fps":ep.get("fps",25),"resolution":ep.get("resolution",1920),
      "dem":assets,"scenes":[{"id":s.get("id"),"duration":s.get("duration"),
      "claims":s.get("claims",[]),"sources":s.get("sources",[])} for s in scenes],
      "publication_status":"DRAFT — verify claims, sources, licenses and render before publication"}
    (a.out/"source-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    notes=["# "+str(ep.get("title_en","Untitled episode")),"",
      f"- Episode ID: {ep.get('id')}","- Narration: Dari","- Subtitles: English",
      f"- Planned duration: {total} seconds","",
      "## Scene plan",""]
    for s in scenes:
        notes += [f"### {s.get('id')} — {s.get('duration')} sec",str(s.get("visual","")),
          "", "**Dari narration:** "+str(s.get("narration_fa","")),
          "", "**English subtitle:** "+str(s.get("subtitle_en","")),""]
    notes += ["## Mandatory editorial checks",
      "- Verify every factual claim against reliable sources.",
      "- Record source URL, access date, license and data version.",
      "- Confirm DEM CRS, horizontal units, vertical datum and NoData treatment.",
      "- Check labels, place names, route geometry and geographic extent.",
      "- Do not publish until a human reviewer approves the final render."]
    (a.out/"production-notes.md").write_text("\n".join(notes)+"\n",encoding="utf-8")
    print(f"Episode pack created: {a.out} | {len(scenes)} scenes | {total:g} seconds")
    print("Files: subtitles-en.srt, source-manifest.json, production-notes.md")

if __name__=="__main__": main()
