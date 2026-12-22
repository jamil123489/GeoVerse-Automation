#!/usr/bin/env python3
"""Create a clearly labelled schematic GIS/surveying animation.
The control points are illustrative, not real Afghan geodetic control data.
"""
from pathlib import Path
import sys
import numpy as np
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from pyproj import Transformer
from shapely.geometry import Point, Polygon

out = Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)
# Illustrative locations around Kabul, transformed to UTM zone 42N.
ll = [(69.10,34.48),(69.18,34.53),(69.27,34.49),(69.22,34.42),(69.12,34.40)]
transformer = Transformer.from_crs("EPSG:4326","EPSG:32642",always_xy=True)
xy = [transformer.transform(lon,lat) for lon,lat in ll]
points = gpd.GeoDataFrame({"id":[f"GCP-{i+1:02d}" for i in range(len(xy))]},
    geometry=[Point(x,y) for x,y in xy], crs="EPSG:32642")
area = Polygon([(min(x for x,y in xy)-1800,min(y for x,y in xy)-1400),
 (max(x for x,y in xy)+1800,min(y for x,y in xy)-1400),
 (max(x for x,y in xy)+1800,max(y for x,y in xy)+1400),
 (min(x for x,y in xy)-1800,max(y for x,y in xy)+1400)])
boundary = gpd.GeoSeries([area],crs="EPSG:32642")
xs=[p.x for p in points.geometry]; ys=[p.y for p in points.geometry]
xmin,xmax=min(xs)-2500,max(xs)+2500; ymin,ymax=min(ys)-2200,max(ys)+2200
fig,ax=plt.subplots(figsize=(12.8,7.2),dpi=100)
fig.patch.set_facecolor("#101b2a")
writer=FFMpegWriter(fps=25,codec="libx264",bitrate=3500,extra_args=["-pix_fmt","yuv420p"])
with writer.saving(fig,str(out),dpi=100):
 for frame in range(100):
  ax.clear(); ax.set_facecolor("#15283b")
  boundary.boundary.plot(ax=ax,color="#d8b46a",linewidth=2)
  ax.set_xlim(xmin,xmax); ax.set_ylim(ymin,ymax); ax.set_aspect("equal",adjustable="box")
  ax.set_xticks(np.linspace(xmin,xmax,6)); ax.set_yticks(np.linspace(ymin,ymax,6))
  ax.grid(True,color="#6d8499",alpha=.38,linestyle=":")
  n=min(5,max(0,int(frame/16)+1))
  if n:
   points.iloc[:n].plot(ax=ax,color="#f2c66d",markersize=90,zorder=4)
   for _,r in points.iloc[:n].iterrows():
    ax.annotate(r["id"],(r.geometry.x,r.geometry.y),xytext=(7,8),
                textcoords="offset points",color="white",fontsize=9)
  if n>=2:
   for i in range(n-1):
    a=points.geometry.iloc[i]; b=points.geometry.iloc[i+1]
    ax.plot([a.x,b.x],[a.y,b.y],color="#4db6ac",linewidth=1.5)
  ax.set_title("GIS WORKFLOW | CONTROL POINTS | UTM ZONE 42N",
               color="white",fontsize=16,pad=16,loc="left")
  ax.set_xlabel("Easting (m) — projected coordinates",color="#dce6ef")
  ax.set_ylabel("Northing (m)",color="#dce6ef")
  ax.tick_params(colors="#b9c9d8",labelsize=8)
  ax.text(.99,.02,"SCHEMATIC — NOT OFFICIAL GEODETIC CONTROL DATA",
          transform=ax.transAxes,ha="right",color="#f2c66d",fontsize=8)
  ax.text(.02,.02,"EPSG:4326 → EPSG:32642 | GeoPandas • Shapely • PyProj",
          transform=ax.transAxes,color="#9fd3d0",fontsize=9)
  writer.grab_frame()
plt.close(fig)
print(f"GIS_SCENE_READY={out}",flush=True)
