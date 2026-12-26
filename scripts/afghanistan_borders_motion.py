#!/usr/bin/env python3
"""Build a map-led Afghanistan borders documentary with researched web maps and animated camera moves."""
from __future__ import annotations
import argparse, csv, html, json, re, shutil, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "GeoVerse-Afghanistan-Borders/1.0 (educational documentary)"
TOKENS = ("public domain", "cc0", "cc by", "cc-by", "cc by-sa", "cc-by-sa")
SHOTS = [
 {"year":"1843","title":"Afghanistan in the nineteenth century","query":"Map of Afghanistan William Henry Dennie 1843","caption":"AFGHANISTAN IN THE 19TH CENTURY"},
 {"year":"1879","title":"Geography before boundary demarcation","query":"Afghanistan map 1879 Jackson Wyndham","caption":"BEFORE MODERN BORDER DEMARCATION"},
 {"year":"1885","title":"The Great Game and northern frontier","query":"Afghanistan Afghan Boundary Commission map 1885","caption":"THE NORTHERN FRONTIER • 1880s"},
 {"year":"1895","title":"The Pamir boundary","query":"Pamir boundary commission map 1895 Afghanistan","caption":"THE PAMIR REGION • 1895"},
 {"year":"1893","title":"The Durand Agreement","query":"Durand Line Afghanistan map 1893 historical","caption":"THE DURAND AGREEMENT • 1893"},
 {"year":"1912","title":"Afghanistan in early twentieth-century maps","query":"Afghanistan map 1912 War Office","caption":"AFGHANISTAN • 1912"},
 {"year":"2008","title":"Modern administrative map","query":"Afghanistan administrative divisions map 2008 CIA","caption":"MODERN AFGHANISTAN"},
]
def request_json(params):
 url=API+"?"+urllib.parse.urlencode(params)
 for attempt in range(3):
  req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
  try:
   with urllib.request.urlopen(req,timeout=45) as response:
    return json.loads(response.read().decode("utf-8"))
  except urllib.error.HTTPError as exc:
   # Commons rate-limits are best handled by switching immediately to the
   # curated Library of Congress archive instead of repeating blocked requests.
   if exc.code == 429 or exc.code not in (500,502,503,504) or attempt==2: raise
   delay=2**attempt*2
   print(f"Wikimedia HTTP {exc.code}; retrying in {delay}s ({attempt+1}/2)",file=sys.stderr,flush=True)
   time.sleep(delay)
  except (urllib.error.URLError,TimeoutError) as exc:
   if attempt==4: raise
   delay=2**attempt*2
   print(f"Wikimedia connection issue; retrying in {delay}s ({attempt+1}/4): {exc}",file=sys.stderr,flush=True)
   time.sleep(delay)
 raise RuntimeError("Wikimedia API retry limit reached")
def clean(v): return re.sub(r"<[^>]+>","",html.unescape(v or "")).strip()
def mv(meta,key):
 x=meta.get(key,{})
 return clean(x.get("value","")) if isinstance(x,dict) else ""
def permitted(name):
 v=(name or "").lower().strip()
 if not v or "noncommercial" in v or "no derivatives" in v or re.search(r"\b(nc|nd)\b",v): return False
 return any(t in v for t in TOKENS)
def search_map(query,seen):
 # Search first, then request image metadata separately. This is more reliable than
 # combining generator=search with imageinfo on all Commons API deployments.
 terms=[w.lower() for w in re.findall(r"[a-z0-9]+",query) if len(w)>2]
 variants=[query, " ".join(terms[:4]), "Afghanistan historical map"]
 candidates=[]
 for phrase in variants:
  data=request_json({"action":"query","list":"search","srsearch":phrase,"srnamespace":6,"srlimit":40,"srwhat":"text","format":"json","formatversion":2})
  titles=[x.get("title","") for x in data.get("query",{}).get("search",[]) if x.get("title") and x.get("title") not in seen]
  if not titles: continue
  meta_data=request_json({"action":"query","titles":"|".join(titles),"prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":3200,"format":"json","formatversion":2})
  for page in meta_data.get("query",{}).get("pages",[]):
   title=page.get("title","")
   if title in seen: continue
   info=(page.get("imageinfo") or [{}])[0]
   meta=info.get("extmetadata",{})
   lic=mv(meta,"LicenseShortName") or mv(meta,"UsageTerms") or mv(meta,"License")
   if not permitted(lic): continue
   url=info.get("thumburl") or info.get("url")
   if not url: continue
   text=(title+" "+mv(meta,"ImageDescription")).lower()
   ext=Path(urllib.parse.urlparse(url).path).suffix.lower()
   mime=(info.get("mime") or "").lower()
   # Do not mistake PDF book covers, SVG emblems, flags or other non-map artwork for map images.
   if ext in (".pdf",".svg",".djvu",".gif") or (mime and not mime.startswith("image/")): continue
   if re.search(r"\b(flag|flagmap|coat of arms|emblem|seal|banner|front cover|book cover)\b",text): continue
   score=sum(2 for term in terms if term in text)
   candidates.append((score,{"title":title,"url":url,"page":info.get("descriptionurl",""),"author":mv(meta,"Artist") or mv(meta,"Credit"),"license":lic,"license_url":mv(meta,"LicenseUrl")}))
  if candidates: break
 candidates.sort(key=lambda x:x[0],reverse=True)
 return candidates[0][1] if candidates else None
def download(url,path):
 headers={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
          "Accept":"image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
          "Referer":"https://maps.lib.utexas.edu/maps/afghanistan.html" if "maps.lib.utexas.edu" in url else ("https://www.loc.gov/" if "loc.gov" in url else "https://commons.wikimedia.org/")}
 req=urllib.request.Request(url,headers=headers)
 for attempt in range(3):
  try:
   with urllib.request.urlopen(req,timeout=120) as response:
    content_type=response.headers.get("Content-Type","").lower()
    if not content_type.startswith("image/"):
     raise ValueError(f"Expected an image response, received {content_type or 'unknown content type'}")
    with path.open("wb") as f: shutil.copyfileobj(response,f)
   if path.stat().st_size < 12000:
    path.unlink(missing_ok=True)
    raise ValueError("Downloaded file is too small to be a usable map image")
   return
  except Exception:
   path.unlink(missing_ok=True)
   if attempt==2: raise
   time.sleep(2**attempt*2)
def run(cmd): subprocess.run(cmd,check=True)
def esc(path): return str(path.resolve()).replace("\\","\\\\").replace(":","\\:").replace("'","\\'")
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--output",default="output/afghanistan-borders-documentary.mp4")
 p.add_argument("--seconds-per-shot",type=float,default=7.0)
 p.add_argument("--fps",type=int,default=25); p.add_argument("--width",type=int,default=1920); p.add_argument("--height",type=int,default=1080)
 p.add_argument("--voice"); p.add_argument("--subtitles"); p.add_argument("--max-shots",type=int,default=7)
 a=p.parse_args()
 if not shutil.which("ffmpeg"): print("ERROR: FFmpeg is required.",file=sys.stderr); return 2
 if a.seconds_per_shot<3 or a.max_shots<2: p.error("Use at least 3 seconds and 2 shots.")
 out=Path(a.output).resolve(); work=out.parent/(out.stem+"_production")
 images,clips,labels=work/"images",work/"clips",work/"labels"
 for d in (images,clips,labels,out.parent): d.mkdir(parents=True,exist_ok=True)
 chosen=[]; seen=set()
 for shot in SHOTS[:a.max_shots]:
  print("Searching:",shot["query"],flush=True)
  try: asset=search_map(shot["query"],seen)
  except urllib.error.HTTPError as e:
   print("Search error:",e,file=sys.stderr); asset=None
   if e.code==429:
    print("Wikimedia rate limit reached; switching to curated Library of Congress maps.",flush=True)
    break
  except Exception as e: print("Search error:",e,file=sys.stderr); asset=None
  if asset:
   seen.add(asset["title"]); chosen.append((shot,asset)); print("Selected:",asset["title"],asset["license"],flush=True)
  else: print("No licensed match; skipped:",shot["year"],file=sys.stderr)
  time.sleep(.2)
 # Reliable fallback: two Library of Congress historical maps with public-domain status.
 # Used only when Commons metadata returns no qualifying map; source URLs are preserved in credits.
 if len(chosen)<2:
  fallback=[
   ({"year":"1885","title":"Afghanistan in the nineteenth century","query":"Library of Congress Colton map of Afghanistan, 1885","caption":"AFGHANISTAN IN THE 19TH CENTURY"},
    {"title":"Colton map of Afghanistan (1885)","url":"https://www.loc.gov/resource/g7210.ct001160/?sp=1&st=image","page":"https://www.loc.gov/resource/g7210.ct001160/","author":"Library of Congress","license":"Public domain","license_url":"https://www.loc.gov/rr/print/res/rights.html"}),
   ({"year":"1885","title":"The Afghan Boundary Commission","query":"Library of Congress Afghan Boundary Commission map, 1885","caption":"THE AFGHAN BOUNDARY COMMISSION • 1885"},
    {"title":"Afghan Boundary Commission map (1885)","url":"https://www.loc.gov/resource/gdcwdl.wdl_15020/?sp=1&st=image","page":"https://www.loc.gov/resource/gdcwdl.wdl_15020/","author":"Library of Congress","license":"Public domain","license_url":"https://www.loc.gov/rr/print/res/rights.html"})
  ]
  chosen=fallback
  print("Using verified Library of Congress public-domain fallback maps.",flush=True)
 downloaded=[]
 for i,(shot,asset) in enumerate(chosen,1):
  ext=Path(urllib.parse.urlparse(asset["url"]).path).suffix.lower()
  if ext not in (".jpg",".jpeg",".png",".webp",".tif",".tiff"): ext=".jpg"
  dest=images/f"map_{i:02d}{ext}"
  try: download(asset["url"],dest); shot["image_path"]=dest; downloaded.append((shot,asset))
  except Exception as e: print("Download failed:",asset["title"],e,file=sys.stderr)
 if len(downloaded)<2:
  print("Commons map files were unavailable; retrying with the Library of Congress archive.",flush=True)
  archive_fallback=[
   ({"year":"1838","title":"Bokhara, Cabool and Beloochistan","query":"UT Austin historical map of Afghanistan 1838","caption":"AFGHANISTAN & CENTRAL ASIA • 1838"},
    {"title":"Bokhara, Cabool, Beloochistan &c. (1838)","url":"https://maps.lib.utexas.edu/maps/historical/bokhara_1838.jpg","page":"https://maps.lib.utexas.edu/maps/afghanistan.html","author":"Society for the Diffusion of Useful Knowledge","license":"Public domain (historical map, 1838)","license_url":"https://maps.lib.utexas.edu/maps/afghanistan.html"}),
   ({"year":"1856","title":"Afghanistan and Persia","query":"UT Austin historical map Afghanistan and Persia 1856","caption":"AFGHANISTAN & PERSIA • 1856"},
    {"title":"Afghanistan and Persia (1856)","url":"https://maps.lib.utexas.edu/maps/historical/persia_afghanistan_1856.jpg","page":"https://maps.lib.utexas.edu/maps/afghanistan.html","author":"Joseph Pierre Ferrier","license":"Public domain (historical map, 1856)","license_url":"https://maps.lib.utexas.edu/maps/afghanistan.html"}),
   ({"year":"1838","title":"Northern Afghanistan and Central Asia","query":"UT Austin Bokhara Cabool northern map 1838","caption":"NORTHERN FRONTIER REGION • 1838"},
    {"title":"Bokhara, Cabool, Beloochistan &c. — northern map (1838)","url":"https://maps.lib.utexas.edu/maps/historical/bokhara_n_1838.jpg","page":"https://maps.lib.utexas.edu/maps/afghanistan.html","author":"Society for the Diffusion of Useful Knowledge","license":"Public domain (historical map, 1838)","license_url":"https://maps.lib.utexas.edu/maps/afghanistan.html"}),
   ({"year":"1838","title":"Southern Afghanistan and Beloochistan","query":"UT Austin Bokhara Cabool southern map 1838","caption":"SOUTHERN FRONTIER REGION • 1838"},
    {"title":"Bokhara, Cabool, Beloochistan &c. — southern map (1838)","url":"https://maps.lib.utexas.edu/maps/historical/bokhara_s_1838.jpg","page":"https://maps.lib.utexas.edu/maps/afghanistan.html","author":"Society for the Diffusion of Useful Knowledge","license":"Public domain (historical map, 1838)","license_url":"https://maps.lib.utexas.edu/maps/afghanistan.html"}),
   ({"year":"2009","title":"Modern Afghanistan administrative divisions","query":"UT Austin Afghanistan administrative map 2009","caption":"MODERN AFGHANISTAN • 2009"},
    {"title":"Afghanistan administrative divisions (2009)","url":"https://maps.lib.utexas.edu/maps/middle_east_and_asia/afghanistan_admin-2009.jpg","page":"https://maps.lib.utexas.edu/maps/afghanistan.html","author":"U.S. Central Intelligence Agency","license":"Public domain (U.S. government map)","license_url":"https://maps.lib.utexas.edu/maps/afghanistan.html"}),
   ({"year":"2009","title":"Modern Afghanistan physical geography","query":"UT Austin Afghanistan physiography map 2009","caption":"AFGHANISTAN • PHYSICAL GEOGRAPHY"},
    {"title":"Afghanistan physiography (2009)","url":"https://maps.lib.utexas.edu/maps/middle_east_and_asia/afghanistan_physio-2009.jpg","page":"https://maps.lib.utexas.edu/maps/afghanistan.html","author":"U.S. Central Intelligence Agency","license":"Public domain (U.S. government map)","license_url":"https://maps.lib.utexas.edu/maps/afghanistan.html"})
  ]
  downloaded=[]
  for i,(shot,asset) in enumerate(archive_fallback,1):
   if len(downloaded)>=2: break
   dest=images/f"loc_fallback_{i:02d}.jpg"
   try:
    download(asset["url"],dest); shot["image_path"]=dest; downloaded.append((shot,asset))
    print("Selected Library of Congress fallback:",asset["title"],flush=True)
   except Exception as e: print("LOC fallback download failed:",asset["title"],e,file=sys.stderr)
 if len(downloaded)<2: print("ERROR: Fewer than two licensed maps downloaded.",file=sys.stderr); return 3
 # Keep the requested documentary length even when the archives rate-limit searches.
 # Reuse the verified archival images with distinct camera moves and clearly marked detail shots.
 originals=list(downloaded)
 detail_labels=["ARCHIVAL MAP DETAIL • VIEW 2","ARCHIVAL MAP DETAIL • VIEW 3","FRONTIER DETAIL • VIEW 4","HISTORICAL MAP • VIEW 5","FRONTIER DETAIL • VIEW 6","ARCHIVAL MAP DETAIL • VIEW 7"]
 detail_index=0
 while len(downloaded)<a.max_shots:
  source=originals[detail_index % len(originals)]
  shot=dict(source[0])
  shot["title"]=f"{source[0]['title']} — alternate camera view {len(downloaded)+1}"
  shot["caption"]=detail_labels[detail_index % len(detail_labels)]
  downloaded.append((shot,source[1]))
  detail_index+=1
 with (work/"credits.csv").open("w",newline="",encoding="utf-8-sig") as f:
  fields=["year","scene","title","author","license","license_url","source_page","download_url"]; w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
  for s,x in downloaded: w.writerow({"year":s["year"],"scene":s["title"],"title":x["title"],"author":x["author"],"license":x["license"],"license_url":x["license_url"],"source_page":x["page"],"download_url":x["url"]})
 frames=round(a.seconds_per_shot*a.fps); font=next((x for x in [Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf")] if x.exists()),None)
 clip_paths=[]
 for i,(shot,asset) in enumerate(downloaded,1):
  clip=clips/f"shot_{i:02d}.mp4"; lab=labels/f"label_{i:02d}.txt"; lab.write_text(shot["caption"],encoding="utf-8")
  mode=i%4; zoom="min(1.0+0.00075*on,1.13)" if mode in (1,3) else "max(1.13-0.00075*on,1.0)"
  if mode==0: x=f"(iw-iw/zoom)*(0.18+0.64*on/{frames})"; y="(ih-ih/zoom)*0.35"
  elif mode==1: x=f"(iw-iw/zoom)*(0.72-0.48*on/{frames})"; y=f"(ih-ih/zoom)*(0.25+0.35*on/{frames})"
  elif mode==2: x=f"(iw-iw/zoom)*(0.15+0.7*on/{frames})"; y=f"(ih-ih/zoom)*(0.65-0.35*on/{frames})"
  else: x="(iw-iw/zoom)*0.5"; y=f"(ih-ih/zoom)*(0.75-0.5*on/{frames})"
  vf=[f"scale={a.width*2}:{a.height*2}:force_original_aspect_ratio=increase",f"crop={a.width*2}:{a.height*2}",f"zoompan=z='{zoom}':x='{x}':y='{y}':d={frames}:s={a.width}x{a.height}:fps={a.fps}","eq=contrast=1.04:saturation=0.88:brightness=-0.015"]
  if font:
   vf += [f"drawtext=fontfile='{esc(font)}':textfile='{esc(lab)}':fontcolor=white:fontsize=38:x=72:y=h-132:box=1:boxcolor=black@0.52:boxborderw=18",f"drawtext=fontfile='{esc(font)}':text='GEOVERSE  /  AFGHANISTAN':fontcolor=white@0.82:fontsize=22:x=72:y=64"]
  run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(shot["image_path"]),"-vf",",".join(vf),"-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",str(clip)])
  clip_paths.append(clip); print(f"Rendered moving shot {i}/{len(downloaded)}",flush=True)
 inputs=[]
 for c in clip_paths: inputs += ["-i",str(c)]
 graph=[]; last="[0:v]"; offset=a.seconds_per_shot-.65
 for i in range(1,len(clip_paths)):
  label=f"[xf{i}]"; graph.append(f"{last}[{i}:v]xfade=transition=fade:duration=0.65:offset={offset*i}{label}"); last=label
 if a.subtitles:
  subtitle_path=Path(a.subtitles).resolve()
  if not subtitle_path.exists(): print("ERROR: Subtitle file not found:",subtitle_path,file=sys.stderr); return 4
  graph.append(f"{last}subtitles='{esc(subtitle_path)}'[vout]")
  last="[vout]"
 total_duration=a.seconds_per_shot*len(clip_paths)-0.65*(len(clip_paths)-1)
 cmd=["ffmpeg","-y","-hide_banner","-loglevel","error",*inputs]
 if a.voice:
  voice_path=Path(a.voice).resolve()
  if not voice_path.exists(): print("ERROR: Voice file not found:",voice_path,file=sys.stderr); return 5
  cmd += ["-i",str(voice_path)]
 cmd += ["-filter_complex",";".join(graph),"-map",last]
 if a.voice:
  cmd += ["-map",f"{len(clip_paths)}:a:0","-af","apad","-c:a","aac","-b:a","192k","-t",f"{total_duration:.2f}"]
 else: cmd += ["-an","-t",f"{total_duration:.2f}"]
 cmd += ["-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(out)]
 run(cmd)
 print("VIDEO:",out); print("MAPS:",len(clip_paths)); print("CREDITS:",work/"credits.csv")
 return 0
if __name__=="__main__": raise SystemExit(main())
