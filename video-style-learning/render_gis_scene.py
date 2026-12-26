#!/usr/bin/env python3
"""Editorial motion-graphics GIS scene; GCPs are schematic, not official."""
from pathlib import Path
import sys
import numpy as np
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.patches import FancyBboxPatch, Circle
from pyproj import Transformer
from shapely.geometry import Point, Polygon

out = Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)

# Illustrative Kabul-area positions only. Never label these as official GCPs.
ll = [(69.10,34.48),(69.18,34.53),(69.27,34.49),(69.22,34.42),(69.12,34.40)]
transformer = Transformer.from_crs("EPSG:4326", "EPSG:32642", always_xy=True)
xy = [transformer.transform(lon, lat) for lon, lat in ll]
points = gpd.GeoDataFrame(
    {"id":[f"GCP-{i+1:02d}" for i in range(len(xy))]},
    geometry=[Point(x,y) for x,y in xy], crs="EPSG:32642"
)
area = Polygon([
    (min(x for x,y in xy)-1800, min(y for x,y in xy)-1400),
    (max(x for x,y in xy)+1800, min(y for x,y in xy)-1400),
    (max(x for x,y in xy)+1800, max(y for x,y in xy)+1400),
    (min(x for x,y in xy)-1800, max(y for x,y in xy)+1400)
])
boundary = gpd.GeoSeries([area], crs="EPSG:32642")
xs = [p.x for p in points.geometry]; ys = [p.y for p in points.geometry]
xmin,xmax=min(xs)-2800,max(xs)+2800
ymin,ymax=min(ys)-2400,max(ys)+2400

# GeoVerse editorial palette: warm cartographic land, teal grid, amber focus.
navy="#101b2a"; mapbg="#172b3b"; land="#344c48"
amber="#efbd62"; teal="#62c8bd"; cream="#f1e7d4"; muted="#a9bac5"
fig = plt.figure(figsize=(12.8,7.2), dpi=100, facecolor=navy)
ax = fig.add_axes([.055,.12,.70,.78])
ax.set_facecolor(mapbg)
writer = FFMpegWriter(fps=25, codec="libx264", bitrate=4200,
                       extra_args=["-pix_fmt","yuv420p"])
frames=150
with writer.saving(fig, str(out), dpi=100):
    for frame in range(frames):
        t=frame/(frames-1)
        ax.clear()
        ax.set_facecolor(mapbg)
        # Restrained camera drift/zoom: editorial, not a static slide.
        zoom=1.0+0.055*t
        cx=(xmin+xmax)/2 + (xmax-xmin)*0.035*t
        cy=(ymin+ymax)/2 + (ymax-ymin)*0.018*t
        halfx=(xmax-xmin)/(2*zoom); halfy=(ymax-ymin)/(2*zoom)
        ax.set_xlim(cx-halfx,cx+halfx); ax.set_ylim(cy-halfy,cy+halfy)
        ax.set_aspect("equal", adjustable="box")
        boundary.plot(ax=ax, facecolor=land, edgecolor=amber, alpha=.24, linewidth=2.2)
        ax.set_xticks(np.linspace(cx-halfx,cx+halfx,6))
        ax.set_yticks(np.linspace(cy-halfy,cy+halfy,6))
        ax.grid(True,color=teal,alpha=.22,linestyle=(0,(2,4)),linewidth=.65)
        ax.tick_params(colors=muted,labelsize=7)
        for spine in ax.spines.values(): spine.set_color("#526b7a")
        # Sequential point reveal and a pulsing active control point.
        n=min(5,int(t*5)+1)
        visible=points.iloc[:n]
        if n>1:
            line_count=min(n-1,max(0,int((t*5-(n-1))*18)+1))
            for i in range(line_count):
                a=points.geometry.iloc[i]; b=points.geometry.iloc[i+1]
                ax.plot([a.x,b.x],[a.y,b.y],color=teal,linewidth=2.1,
                        solid_capstyle="round",zorder=3)
        visible.plot(ax=ax,color=amber,markersize=76,edgecolor=cream,
                     linewidth=.8,zorder=5)
        for _,r in visible.iterrows():
            ax.annotate(r["id"],(r.geometry.x,r.geometry.y),
                        xytext=(9,10),textcoords="offset points",
                        color=cream,fontsize=8,weight="bold",
                        bbox=dict(boxstyle="round,pad=.25",fc=navy,ec="none",alpha=.85))
        active=points.geometry.iloc[n-1]
        pulse=(frame%25)/25
        ax.add_patch(Circle((active.x,active.y), radius=220+480*pulse,
                            fill=False,edgecolor=amber,linewidth=1.2,
                            alpha=.75*(1-pulse),zorder=4))
        # Text-free GIS view: avoid font glyph fallback boxes.
        ax.set_xlabel("")
        ax.set_ylabel("")

        # Right-side editorial information panel.
        panel=fig.add_axes([.785,.16,.18,.70]); panel.set_axis_off()
        panel.add_patch(FancyBboxPatch((0,0),1,1,boxstyle="round,pad=.02",
                         transform=panel.transAxes,fc="#1b3040",
                         ec="#526b7a",lw=1))
        # Text-free information panel; retain only the visual GIS control-point animation.
        # Timeline progress bar.
        fig.patches.clear()
        fig.patches.append(plt.Rectangle((.055,.065),.89,.006,
                            transform=fig.transFigure,fc="#405766",ec="none"))
        fig.patches.append(plt.Rectangle((.055,.065),.89*t,.006,
                            transform=fig.transFigure,fc=amber,ec="none"))
        # No footer text in rendered frames.
        writer.grab_frame()
plt.close(fig)
print(f"GIS_MOTION_SCENE_READY={out}", flush=True)
