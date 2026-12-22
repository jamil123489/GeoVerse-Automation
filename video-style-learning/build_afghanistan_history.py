#!/usr/bin/env python3
"""GeoVerse animated historical boundaries documentary.
Historical imperial extents are deliberately schematic, not cadastral boundaries.
"""
from pathlib import Path
import json, subprocess, requests, math
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.patches import Polygon as MplPolygon
from shapely.geometry import shape, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from matplotlib.font_manager import FontProperties

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"output"/"afghanistan-history"
ASSETS=OUT/"assets"; OUT.mkdir(parents=True,exist_ok=True); ASSETS.mkdir(exist_ok=True)
VOICE=ROOT/"content"/"longform"/"afghanistan-borders"/"voiceover-history-fa.txt"
MODEL=ASSETS/"ganji-male.onnx"; CONFIG=ASSETS/"ganji-male.onnx.json"
GEOJSON=ASSETS/"countries.geojson"
SATELLITE=ASSETS/"afghanistan-satellite.jpg"
FONT="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
W,H=1920,1080; FPS=25; RENDER_FPS=10
def fetch(url,path,minsize=1000):
    if path.exists() and path.stat().st_size>minsize: return
    r=requests.get(url,timeout=180); r.raise_for_status()
    if len(r.content)<=minsize: raise RuntimeError("Downloaded asset too small: "+url)
    path.write_bytes(r.content)
def run(cmd,**kw):
    print("+"," ".join(map(str,cmd)),flush=True); subprocess.run(list(map(str,cmd)),check=True,**kw)
def geom_patch(ax,geom,face,edge,alpha=.5,lw=1.5,ls="-",z=3):
    geoms=list(geom.geoms) if hasattr(geom,"geoms") else [geom]
    for g in geoms:
        if g.geom_type=="Polygon":
            ax.add_patch(MplPolygon(list(g.exterior.coords),closed=True,facecolor=face,
                         edgecolor=edge,alpha=alpha,linewidth=lw,linestyle=ls,zorder=z))
            for ring in g.interiors:
                ax.add_patch(MplPolygon(list(ring.coords),closed=True,facecolor="#142334",
                             edgecolor=edge,alpha=1,linewidth=.4,zorder=z+0.1))
def main():
    fetch("https://huggingface.co/SadeghK/persian-text-to-speech/resolve/b39b34cd4fda314473ff8cd1ba8a4434a6d8f5b3/farsi/ganji/epoch%3D5719-step%3D2609600-ganji.onnx",MODEL,10_000_000)
    fetch("https://huggingface.co/SadeghK/persian-text-to-speech/resolve/b39b34cd4fda314473ff8cd1ba8a4434a6d8f5b3/farsi/ganji/epoch%3D5719-step%3D2609600-ganji.onnx.json",CONFIG,1000)
    fetch("https://raw.githubusercontent.com/datasets/geo-countries/master/data/countries.geojson",GEOJSON,100_000)
    world=json.loads(GEOJSON.read_text(encoding="utf-8"))
    # Esri World Imagery satellite basemap; attribution is burned into the video.
    satellite_ok=False
    if not SATELLITE.exists() or SATELLITE.stat().st_size<100_000:
      try:
        url=("https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
             "?bbox=42,22,80,43&bboxSR=4326&imageSR=4326&size=1920,1080"
             "&format=jpg&f=image")
        rr=requests.get(url,timeout=180); rr.raise_for_status()
        if len(rr.content)>100_000: SATELLITE.write_bytes(rr.content)
      except Exception as exc:
        print("SATELLITE_BASEMAP_UNAVAILABLE; using shaded relief fallback:",exc,flush=True)
    satellite_ok=SATELLITE.exists() and SATELLITE.stat().st_size>100_000
    keep={"Afghanistan","Iran","Pakistan","India","China","Tajikistan","Uzbekistan","Turkmenistan"}
    features=[f for f in world["features"] if f["properties"].get("name") in keep]
    countries={f["properties"]["name"]:shape(f["geometry"]) for f in features}
    afghan=countries["Afghanistan"]
    # Schematic zones of Durrani influence at different stages, not exact borders.
    core=Polygon([(60.3,29.0),(62.2,32.0),(60.5,34.8),(63.5,36.5),(67.0,37.2),(70.2,35.8),(71.0,33.0),(68.5,30.0),(65.5,29.0)])
    west=Polygon([(56.0,31.0),(58.0,35.0),(61.0,37.0),(64.0,38.5),(66.0,36.0),(63.5,33.0),(61.0,30.0)])
    east=Polygon([(67.0,34.0),(70.0,36.5),(74.0,35.0),(77.0,32.0),(75.0,28.0),(72.0,26.0),(69.0,29.0)])
    south=Polygon([(60.0,27.0),(64.0,29.0),(68.0,28.0),(70.0,25.0),(67.0,23.0),(63.0,24.0)])
    north=Polygon([(61.0,35.5),(65.0,39.0),(70.0,40.5),(73.0,38.0),(70.0,36.0),(66.0,35.0)])
    empire_max=unary_union([core,west,east,south,north])
    # Deliberately approximate visual zones of contraction and later state consolidation.
    stages=[
      (1747,"1747 | FOUNDATION OF THE DURRANI STATE",core,"KANDAHAR • THE FIRST POLITICAL CORE"),
      (1760,"1760s | DURRANI EXPANSION",empire_max,"APPROXIMATE IMPERIAL REACH AND SPHERES OF INFLUENCE"),
      (1772,"AFTER 1772 | DECLINING IMPERIAL CONTROL",unary_union([core,west,east]),"AFTER AHMAD SHAH • GRADUAL LOSS OF CONTROL"),
      (1826,"1826 | DOST MOHAMMAD KHAN",core,"POWER CONSOLIDATES AROUND KABUL"),
      (1857,"1857 | HERAT AND THE WESTERN FRONTIER",unary_union([core,west]),"TREATY OF PARIS • QAJAR CLAIM TO HERAT ENDS"),
      (1873,"1872–1873 | THE NORTHERN FRONTIER",unary_union([core,west,north]),"ANGLO-RUSSIAN UNDERSTANDING • AMU DARYA"),
      (1885,"1885 | THE PANJDEH CRISIS",unary_union([core,west,north]),"RUSSIAN ADVANCE • FRONTIER NEGOTIATIONS"),
      (1893,"1893 | THE DURAND AGREEMENT",unary_union([core,west,north]),"AGREEMENT WITH BRITISH INDIA • DISPUTED LEGACY"),
      (1895,"1895 | THE PAMIRS AND WAKHAN",unary_union([core,west,north]),"DELIMITATION OF THE EASTERN NORTHERN FRONTIER"),
      (1921,"1919–1921 | INDEPENDENCE AND TREATIES",afghan,"FOREIGN-POLICY INDEPENDENCE • FRONTIER FRAMEWORK"),
      (1935,"1935–TODAY | MODERN STATE BOUNDARIES",afghan,"CONTEMPORARY AFGHANISTAN • NEIGHBOURING STATES"),
    ]
    # Plot regional geography in lon/lat; border geometry from Natural Earth.
    bg="#101d2c"; sea="#142a3a"; land="#263e42"; cream="#f3ead8"
    gold="#e9b75e"; teal="#67c9bd"; red="#df866f"; muted="#9fb1bf"
    fig=plt.figure(figsize=(W/100,H/100),dpi=100,facecolor=bg)
    ax=fig.add_axes([.055,.10,.89,.82]); ax.set_facecolor(sea)
    if satellite_ok:
      import matplotlib.image as mpimg
      sat=mpimg.imread(SATELLITE)
      ax.imshow(sat,extent=(42,80,22,43),origin="upper",aspect="auto",zorder=0)
    else:
      ax.set_facecolor(sea)
    # Persian font rendering; if shaping libs are absent, font still renders Arabic glyphs.
    fp=None
    ax.set_xlim(42,80); ax.set_ylim(22,43); ax.set_aspect("equal")
    # Country outlines, subdued so the satellite imagery remains the visual background.
    for name,g in countries.items():
        geom_patch(ax,g,"none","#c6d0d4",.72,1.0,z=1)
        rp=g.representative_point()
        labels={"Afghanistan":"AFGHANISTAN","Iran":"IRAN","Pakistan":"PAKISTAN","India":"INDIA","China":"CHINA","Tajikistan":"TAJIKISTAN","Uzbekistan":"UZBEKISTAN","Turkmenistan":"TURKMENISTAN"}
        ax.text(rp.x,rp.y,labels[name],color="#b6c4ca",fontsize=10,
                ha="center",va="center",zorder=2)
    # Do not show the modern national outline during earlier historical chapters.
    # It appears only in the 1919–today chapters as a clearly separate reference.
    ax.set_xticks(range(42,81,4)); ax.set_yticks(range(22,44,3))
    ax.grid(color="#5b7a89",alpha=.22,linestyle=(0,(2,5)),linewidth=.65)
    ax.tick_params(colors=muted,labelsize=8)
    for s in ax.spines.values(): s.set_color("#526b7a")
    ax.set_xlabel("LONGITUDE",color=muted,fontsize=9)
    ax.set_ylabel("LATITUDE",color=muted,fontsize=9)
    # A schematic Durand trace is deliberately labeled approximate.
    durand=[(71.1,34.0),(71.5,33.0),(70.8,32.0),(70.2,31.0),(69.8,30.0),(69.5,29.0),(69.2,28.0),(68.5,27.0),(67.5,26.5)]
    # Amu Darya approximate river/boundary segment.
    amu=[(61.5,37.3),(64.0,37.1),(67.0,37.2),(70.0,37.0),(73.0,37.2)]
    audio=OUT/"narration.wav"
    if not audio.exists() or audio.stat().st_size<100_000:
      run(["piper","--model",str(MODEL),"--config",str(CONFIG),"--output_file",str(audio)], input=VOICE.read_text(encoding="utf-8"),text=True,encoding="utf-8")
    audio_seconds=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
    total=len(stages); frames_per=max(88,math.ceil((audio_seconds+5)/total*RENDER_FPS))
    print(f"NARRATION_SECONDS={audio_seconds:.1f}; FRAMES_PER_STAGE={frames_per}",flush=True)
    video=OUT/"maps-animation.mp4"
    writer=FFMpegWriter(fps=RENDER_FPS,codec="libx264",bitrate=6500,extra_args=["-pix_fmt","yuv420p"])
    dynamic_artists=[]
    with writer.saving(fig,str(video),dpi=100):
      for idx,(year,title,extent,subtitle) in enumerate(stages):
        for k in range(frames_per):
          for artist in dynamic_artists:
            try: artist.remove()
            except Exception: pass
          dynamic_artists=[]
          t=k/(frames_per-1)
          # Cinematic map reveal: progressive territory growth, camera travel and layered glow.
          ease=t*t*(3-2*t)
          bounds=extent.bounds
          minx,miny,maxx,maxy=bounds
          pad=max(1.0,(maxx-minx)*.10)
          # Reveal the historical extent from west to east instead of fading a static polygon.
          reveal_x=minx-pad+(maxx-minx+2*pad)*ease
          revealed=extent.intersection(box(minx-pad,miny-pad,reveal_x,maxy+pad))
          # Editorial camera move: establish region, then push toward the changing frontier.
          target=extent.representative_point()
          cx=61.0*(1-ease)+target.x*ease
          cy=32.4*(1-ease)+target.y*ease
          zoom=1.0+0.20*math.sin(math.pi*t/2)
          halfx=19.0/zoom; halfy=10.5/zoom
          ax.set_xlim(cx-halfx,cx+halfx); ax.set_ylim(cy-halfy,cy+halfy)
          # Soft outer glow + bright boundary + rich translucent fill.
          geoms=list(revealed.geoms) if hasattr(revealed,"geoms") else [revealed]
          for g in geoms:
            if g.geom_type=="Polygon" and not g.is_empty:
              for lw,alpha in ((8,.08),(4,.16),(1.8,.72)):
                patch=MplPolygon(list(g.exterior.coords),closed=True,facecolor=gold,
                    edgecolor=gold,alpha=alpha if lw<2 else 0,
                    linewidth=lw,linestyle="-",zorder=4)
                ax.add_patch(patch); dynamic_artists.append(patch)
          # The modern Afghanistan boundary is intentionally withheld until 1921.
          # Earlier chapters show only the dated historical extent being transformed.
          if year>=1921:
            for g in ([afghan] if afghan.geom_type=="Polygon" else afghan.geoms):
              p=MplPolygon(list(g.exterior.coords),closed=True,fill=False,
                           edgecolor=teal,linewidth=2.4,zorder=7)
              ax.add_patch(p); dynamic_artists.append(p)
          # Animate key boundary features only from their historical period onward.
          if year>=1873:
            ln,=ax.plot(*zip(*amu),color=teal,linewidth=2.2,
                        linestyle=(0,(4,3)),alpha=min(1,ease*1.5),zorder=8)
            dynamic_artists.append(ln)
          if year>=1893:
            ln,=ax.plot(*zip(*durand),color=red,linewidth=2.5,
                        linestyle=(0,(3,3)),alpha=min(1,ease*1.5),zorder=9)
            dynamic_artists.append(ln)
          # Pulsing geographic focal point with concentric rings.
          pulse=(k%60)/60
          for size,alpha in ((180+420*pulse,.30*(1-pulse)),(42,1)):
            sc=ax.scatter([65.7],[33.9],s=size,color=gold,edgecolors=cream,
                          linewidths=.8,alpha=alpha,zorder=10)
            dynamic_artists.append(sc)
          # Replace minimal header with a cinematic chapter panel and progress marker.
          for txt in list(fig.texts): txt.remove()
          fig.text(.055,.955,"GEOVERSE  /  AFGHANISTAN ATLAS",color=gold,
                   fontsize=13,weight="bold")
          fig.text(.945,.955,"HISTORY  •  GIS  •  CARTOGRAPHY",color=muted,
                   fontsize=10,ha="right")
          fig.text(.055,.885+.018*(1-min(1,t*3)),title,color=cream,fontsize=25,weight="bold",alpha=min(1,t*3))
          fig.text(.055,.845+.012*(1-min(1,t*3)),subtitle,color="#d6c9aa",fontsize=13,alpha=min(1,t*3))
          # Era chip and legend: distinguish historic influence from modern borders.
          fig.text(.945,.885,str(year),color=gold,fontsize=27,weight="bold",ha="right")
          fig.text(.945,.845,"APPROX. HISTORICAL EXTENT",color=gold,fontsize=10,ha="right")
          if year>=1921:
            fig.text(.945,.815,"MODERN AFGHANISTAN BORDER",color=teal,fontsize=10,ha="right")
          else:
            fig.text(.945,.815,"HISTORICAL FRONTIER IN TRANSITION",color=gold,fontsize=10,ha="right")
          fig.text(.50,.055,"IMAGERY: ESRI, MAXAR, EARTHSTAR GEOGRAPHICS & CONTRIBUTORS",
                   color="#f0eee8",fontsize=7,ha="center",alpha=.85)
          # Timeline progression and chapter ticks.
          fig.patches.clear()
          fig.patches.extend([
            plt.Rectangle((.055,.025),.89,.008,transform=fig.transFigure,fc="#344b5a",ec="none"),
            plt.Rectangle((.055,.025),.89*((idx+ease)/total),.008,transform=fig.transFigure,fc=gold,ec="none")
          ])
          writer.grab_frame()
    plt.close(fig)
    # Male Persian narrator: Ganji voice, Apache-2.0 ONNX model.
    final=OUT/"GeoVerse-Afghanistan-Borders-History.mp4"
    # Freeze last map frame if narration is slightly longer than map animation.
    run(["ffmpeg","-y","-i",str(video),"-i",str(audio),"-filter_complex",
         "[0:v]minterpolate=fps=25:mi_mode=blend,format=yuv420p[v];[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]",
         "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast",
         "-crf","20","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",
         "-metadata","title=GeoVerse | Afghanistan: From Ahmad Shah Durrani to Modern Borders",
         str(final)])
    print("VIDEO_READY="+str(final),flush=True)
if __name__=="__main__": main()
