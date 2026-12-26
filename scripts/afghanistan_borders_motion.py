#!/usr/bin/env python3
"""Build a map-led Afghanistan borders documentary with researched web maps and animated camera moves."""
from __future__ import annotations
import argparse, csv, html, json, re, shutil, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
from io import BytesIO
import math
from PIL import Image, ImageDraw

API = "https://commons.wikimedia.org/w/api.php"
UA = "GeoVerse-Afghanistan-Borders/1.0 (educational documentary)"
TOKENS = ("public domain", "cc0", "cc by", "cc-by", "cc by-sa", "cc-by-sa")
SHOTS = [
 {"year":"1843","title":"Afghanistan in the nineteenth century","query":"Map of Afghanistan William Henry Dennie 1843","caption":"AFGHANISTAN IN THE 19TH CENTURY"},
 {"year":"1879","title":"Geography before boundary demarcation","query":"Afghanistan map 1879 Jackson Wyndham","caption":"BEFORE MODERN BORDER DEMARCATION"},
 {"year":"1885","title":"The Great Game and northern frontier","query":"Afghanistan Afghan Boundary Commission map 1885","caption":"THE NORTHERN FRONTIER • 1880s"},
 {"year":"1893","title":"The Durand Agreement","query":"Durand Line Afghanistan map 1893 historical","caption":"THE DURAND AGREEMENT • 1893"},
 {"year":"1895","title":"The Pamir boundary","query":"Pamir boundary commission map 1895 Afghanistan","caption":"THE PAMIR REGION • 1895"},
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
  meta_data=request_json({"action":"query","titles":"|".join(titles),"prop":"imageinfo","iiprop":"url|mime|extmetadata","iiurlwidth":1600,"format":"json","formatversion":2})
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
def create_osm_views(images_dir):
 z=5; xs=range(20,24); ys=range(11,14); tile_size=256
 mosaic=Image.new("RGB",(len(xs)*tile_size,len(ys)*tile_size),(238,238,238))
 carto_used=False
 for x in xs:
  for y in ys:
   data=None
   urls=[f"https://tile.openstreetmap.org/{z}/{x}/{y}.png",
         f"https://basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png"]
   for tile_url in urls:
    try:
     req=urllib.request.Request(tile_url,headers={"User-Agent":"GeoVerse-Automation/1.0 (https://github.com/jamil123489/GeoVerse-Automation)","Accept":"image/png"})
     with urllib.request.urlopen(req,timeout=45) as response:
      if not response.headers.get("Content-Type","").lower().startswith("image/"): raise ValueError("Map tile endpoint did not return an image")
      data=response.read()
     if "cartocdn" in tile_url: carto_used=True
     break
    except Exception as exc:
     print("Tile source unavailable:",tile_url,exc,file=sys.stderr)
   if not data: raise RuntimeError(f"Unable to retrieve open map tile {z}/{x}/{y}")
   tile=Image.open(BytesIO(data)).convert("RGB")
   mosaic.paste(tile,((x-xs.start)*tile_size,(y-ys.start)*tile_size))
   time.sleep(1.0)
 def px(lon): return (lon+180)/360*(2**z)*tile_size-xs.start*tile_size
 def py(lat):
  rad=math.radians(lat)
  return (1-math.asinh(math.tan(rad))/math.pi)/2*(2**z)*tile_size-ys.start*tile_size
 views=[]
 for idx,(west,east,caption,title) in enumerate([
  (45,85,"MODERN AFGHANISTAN • REGIONAL CONTEXT","OpenStreetMap regional view"),
  (50,80,"AFGHANISTAN TODAY • NATIONAL FRONTIER","OpenStreetMap Afghanistan close view")
 ],1):
  crop=mosaic.crop((int(px(west)),int(py(42)),int(px(east)),int(py(25))))
  draw=ImageDraw.Draw(crop)
  draw.rectangle((0,crop.height-24,crop.width,crop.height),fill=(255,255,255))
  attribution="© OpenStreetMap contributors" + (" • © CARTO" if carto_used else "")
  draw.text((8,crop.height-19),attribution,fill=(45,45,45))
  path=images_dir/f"modern_osm_{idx}.png"; crop.save(path,optimize=True)
  shot={"year":"present","title":title,"query":"OpenStreetMap current Afghanistan borders","caption":caption,"image_path":path}
  asset={"title":title,"url":"https://www.openstreetmap.org/#map=5/34.5/66.0","page":"https://www.openstreetmap.org/copyright","author":"OpenStreetMap contributors","license":"Open Database License (ODbL) 1.0","license_url":"https://www.openstreetmap.org/copyright"}
  views.append((shot,asset))
 return views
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
 curated=[
  ({"year":"1843","title":"Map of Afghanistan — William Henry Dennie","query":"Map of Afghanistan 1843","caption":"AFGHANISTAN • 1843"},
   {"title":"Map of Afghanistan (William Henry Dennie), 1843","url":"https://upload.wikimedia.org/wikipedia/commons/9/95/Map_of_Afghanistan_%28William_Henry_Dennie%29.jpg","page":"https://commons.wikimedia.org/wiki/File:Map_of_Afghanistan_(William_Henry_Dennie).jpg","author":"William Henry Dennie; William Edward Steele","license":"Public Domain Mark 1.0","license_url":"https://creativecommons.org/publicdomain/mark/1.0/"}),
  ({"year":"1860","title":"Afghanistan and Central Asia — 1860 reconstruction","query":"Afghanistan 1860 historical borders","caption":"CENTRAL ASIA • 1860"},
   {"title":"Afghanistan 1860","url":"https://upload.wikimedia.org/wikipedia/commons/7/7b/Afghanistan_1860.png","page":"https://commons.wikimedia.org/wiki/File:Afghanistan_1860.png","author":"Noorullah21","license":"CC BY-SA 4.0","license_url":"https://creativecommons.org/licenses/by-sa/4.0/"}),
  ({"year":"1875","title":"Afghanistan circa 1875","query":"Map of Afghanistan circa 1875","caption":"AFGHANISTAN • CIRCA 1875"},
   {"title":"Map of Afghanistan ca. 1875 (published 1879)","url":"https://upload.wikimedia.org/wikipedia/commons/thumb/c/c1/Map_of_Afghanistan_ca_1875.png/1280px-Map_of_Afghanistan_ca_1875.png","page":"https://commons.wikimedia.org/wiki/File:Map_of_Afghanistan_ca_1875.png","author":"Josef Chavanne","license":"Public Domain Mark 1.0","license_url":"https://creativecommons.org/publicdomain/mark/1.0/"}),
  ({"year":"1879","title":"Afghanistan map — Jackson and Wyndham","query":"Afghanistan map Jackson Wyndham 1879","caption":"AFGHANISTAN • 1879"},
   {"title":"Afghanistan: a map (Jackson and Wyndham), 1879","url":"https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Afghanistan_-_a_map_LOC_2004629229.jpg/1280px-Afghanistan_-_a_map_LOC_2004629229.jpg","page":"https://commons.wikimedia.org/wiki/File:Afghanistan_-_a_map_LOC_2004629229.jpg","author":"P. Jackson; W. Wyndham","license":"Public Domain Mark 1.0","license_url":"https://creativecommons.org/publicdomain/mark/1.0/"}),
  ({"year":"1893","title":"Afghan frontier — Constable atlas","query":"Afghan frontier map 1893","caption":"THE AFGHAN FRONTIER • 1893"},
   {"title":"Western Punjab and the Afghan Frontier, 1893","url":"https://upload.wikimedia.org/wikipedia/commons/thumb/c/ca/Map_of_Western_Punjab_and_the_Afghan_Frontier_of_the_British_Indian_Empire%2C_from_the_Constable%27s_Hand_Atlas_of_India_%281893%29.jpg/1280px-Map_of_Western_Punjab_and_the_Afghan_Frontier_of_the_British_Indian_Empire%2C_from_the_Constable%27s_Hand_Atlas_of_India_%281893%29.jpg","page":"https://commons.wikimedia.org/wiki/File:Map_of_Western_Punjab_and_the_Afghan_Frontier_of_the_British_Indian_Empire,_from_the_Constable's_Hand_Atlas_of_India_(1893).jpg","author":"The Edinburgh Geographical Institute; John Bartholomew and Co.","license":"Public Domain Mark 1.0","license_url":"https://creativecommons.org/publicdomain/mark/1.0/"}),
  ({"year":"1900","title":"Afghanistan and neighbouring countries","query":"Afghanistan neighbouring countries map 1900","caption":"AFGHANISTAN & NEIGHBOURS • 1900"},
   {"title":"Afghanistan und seine Nachbarländer (1900)","url":"https://upload.wikimedia.org/wikipedia/commons/thumb/6/6d/Afghanistan_und_seine_Nachbarl%C3%A4nder.jpg/1258px-Afghanistan_und_seine_Nachbarl%C3%A4nder.jpg","page":"https://commons.wikimedia.org/wiki/File:Afghanistan_und_seine_Nachbarländer.jpg","author":"Carl Flemming (Firm)","license":"Public Domain Mark 1.0","license_url":"https://creativecommons.org/publicdomain/mark/1.0/"})
 ]
 chosen=curated[:max(1,a.max_shots-1)]
 for shot,asset in chosen: print("Curated historical map:",asset["title"],asset["license"],flush=True)
 downloaded=[]
 for i,(shot,asset) in enumerate(chosen,1):
  ext=Path(urllib.parse.urlparse(asset["url"]).path).suffix.lower()
  if ext not in (".jpg",".jpeg",".png",".webp",".tif",".tiff"): ext=".jpg"
  dest=images/f"map_{i:02d}{ext}"
  try:
   download(asset["url"],dest); shot["image_path"]=dest; downloaded.append((shot,asset))
   time.sleep(1.0)
  except Exception as e: print("Download failed:",asset["title"],e,file=sys.stderr)
 try:
  osm_views=create_osm_views(images)
  # Reserve the final scene for a current, open-data border map.
  if len(downloaded)>=a.max_shots: downloaded=downloaded[:a.max_shots-1]
  downloaded.extend(osm_views[:max(1,a.max_shots-len(downloaded))])
 except Exception as e:
  print("OpenStreetMap fallback unavailable:",e,file=sys.stderr)
 if len(downloaded)<2: print("ERROR: Fewer than two usable map images are available.",file=sys.stderr); return 3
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
