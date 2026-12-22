#!/usr/bin/env python3
"""Build GeoVerse 2D satellite and 3D terrain stills from sourced imagery + a local DEM.

Download Copernicus DEM GLO-30/GLO-90 from the Copernicus Data Space Browser,
mosaic/clip it to Afghanistan, then run:
  python gis/afghanistan_3d/build_satellite_terrain.py --dem /path/to/copernicus_dem.tif

The script fetches an Esri World Imagery export for the national overview and
creates 2D and 3D PNGs. For commercial publication, verify the current Esri
basemap terms/attribution for the exact service and retain the on-image credit.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import urllib.request

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject, transform_bounds
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource

WEST, SOUTH, EAST, NORTH = 60.4, 29.0, 75.1, 38.5
ESRI_EXPORT = (
    "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
    "?bbox=60.4,29.0,75.1,38.5&bboxSR=4326&imageSR=4326"
    "&size=2400,1600&format=jpg&f=image"
)
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "afghanistan-3d"
ASSETS = ROOT / "assets" / "afghanistan-3d"

def fetch_imagery(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(ESRI_EXPORT, headers={"User-Agent": "GeoVerse-Academic-Visualization/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        data = response.read()
    if len(data) < 100_000:
        raise RuntimeError("Satellite image response is unexpectedly small.")
    path.write_bytes(data)
    Image.open(path).verify()

def read_dem(path: Path, width: int = 480, height: int = 480):
    from rasterio.transform import from_bounds
    with rasterio.open(path) as src:
        bounds = transform_bounds("EPSG:4326", src.crs, WEST, SOUTH, EAST, NORTH, densify_pts=21)
        window = rasterio.windows.from_bounds(*bounds, transform=src.transform)
        window = window.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
        if window.width <= 0 or window.height <= 0:
            raise RuntimeError("DEM does not overlap Afghanistan extent.")
        source = src.read(1, window=window, masked=True).filled(np.nan).astype("float32")
        source_transform = src.window_transform(window)
        source_crs = src.crs
        source_nodata = src.nodata
    target = np.full((height, width), np.nan, dtype="float32")
    target_transform = from_bounds(WEST, SOUTH, EAST, NORTH, width, height)
    reproject(
        source=source, destination=target,
        src_transform=source_transform, src_crs=source_crs, src_nodata=source_nodata,
        dst_transform=target_transform, dst_crs="EPSG:4326", dst_nodata=np.nan,
        resampling=Resampling.bilinear
    )
    valid = np.isfinite(target)
    if valid.sum() < target.size * 0.5:
        raise RuntimeError("DEM contains too many NoData cells in the requested extent.")
    p1, p50, p95, p99 = np.nanpercentile(target, [1, 50, 95, 99])
    print(f"Afghanistan DEM elevation p1/p50/p95/p99: {p1:.0f}/{p50:.0f}/{p95:.0f}/{p99:.0f} m")
    if p1 < -500 or p50 < 100 or p95 < 500 or p99 > 8500:
        raise RuntimeError("DEM elevation sanity check failed; refusing to render a false 3D terrain.")
    # Keep NoData as NaN: do not fill gaps with the median, which creates false flat plateaus.
    return target, (WEST, EAST, SOUTH, NORTH), "EPSG:4326"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dem", required=True, help="Local Copernicus DEM or SRTM GeoTIFF")
    parser.add_argument("--imagery", help="Optional local satellite JPEG; otherwise fetch Esri World Imagery")
    args = parser.parse_args()
    dem_path = Path(args.dem).expanduser().resolve()
    if not dem_path.exists():
        raise FileNotFoundError(dem_path)
    OUT.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    imagery_path = Path(args.imagery).expanduser().resolve() if args.imagery else ASSETS / "esri-world-imagery-afghanistan.jpg"
    if not imagery_path.exists():
        print("Fetching satellite basemap export...")
        fetch_imagery(imagery_path)
    satellite = np.asarray(Image.open(imagery_path).convert("RGB"))
    elevation, extent, dem_crs = read_dem(dem_path)
    west, east, south, north = extent

    # 2D satellite map with DEM-derived hillshade as a restrained overlay.
    mid_lat = (south + north) / 2.0
    dx = 111320.0 * np.cos(np.deg2rad(mid_lat)) * (east - west) / elevation.shape[1]
    dy = 110574.0 * (north - south) / elevation.shape[0]
    hill = LightSource(azdeg=315, altdeg=42).hillshade(
        np.ma.masked_invalid(elevation), vert_exag=1.0, dx=dx, dy=dy
    )
    fig, ax = plt.subplots(figsize=(16, 10), dpi=150)
    ax.imshow(satellite, extent=(WEST, EAST, SOUTH, NORTH), origin="upper")
    ax.imshow(hill, extent=(west, east, south, north), cmap="gray", alpha=0.20, origin="upper")
    ax.set_xlim(WEST, EAST); ax.set_ylim(SOUTH, NORTH)
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
    ax.set_title("AFGHANISTAN | SATELLITE + TERRAIN SHADE", loc="left", color="white", pad=16, fontsize=18)
    ax.set_facecolor("#101820")
    ax.text(0.01, 0.02, "Imagery: Esri, Maxar, Earthstar Geographics & contributors | Terrain: supplied DEM",
            transform=ax.transAxes, color="white", fontsize=7,
            bbox={"facecolor":"black","alpha":0.55,"edgecolor":"none"})
    fig.savefig(OUT / "afghanistan-2d-satellite.png", bbox_inches="tight", facecolor="#101820")
    plt.close(fig)

    # Reproject the satellite texture to the DEM grid for a true image-draped 3D surface.
    from rasterio.transform import from_bounds
    src_transform = from_bounds(WEST, SOUTH, EAST, NORTH, satellite.shape[1], satellite.shape[0])
    dst_rgb = np.zeros((elevation.shape[0], elevation.shape[1], 3), dtype=np.uint8)
    for band in range(3):
        reproject(
            source=satellite[:, :, band], destination=dst_rgb[:, :, band],
            src_transform=src_transform, src_crs="EPSG:4326",
            dst_transform=from_bounds(west, south, east, north, elevation.shape[1], elevation.shape[0]),
            dst_crs=dem_crs, resampling=Resampling.bilinear
        )
    # Use geographic coordinates only for a national overview; vertical scale is visually
    # exaggerated slightly and explicitly disclosed in the graphic.
    yy, xx = np.mgrid[0:elevation.shape[0], 0:elevation.shape[1]]
    x = west + xx * (east-west) / (elevation.shape[1]-1)
    y = north - yy * (north-south) / (elevation.shape[0]-1)
    z = np.ma.masked_invalid(elevation / 1000.0)
    stride = 2
    fig = plt.figure(figsize=(16, 10), dpi=150)
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(x[::stride,::stride], y[::stride,::stride], z[::stride,::stride],
                    facecolors=dst_rgb[::stride,::stride] / 255.0,
                    linewidth=0, antialiased=True, shade=True)
    ax.view_init(elev=38, azim=-62)
    ax.set_box_aspect((1.45, 1.0, 0.42))
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); ax.set_zlabel("Elevation (km)")
    ax.set_title("AFGHANISTAN | 3D SATELLITE TERRAIN", loc="left", color="white", pad=18, fontsize=18)
    ax.text2D(0.02, 0.02,
        "Satellite texture: Esri, Maxar, Earthstar Geographics & contributors | Elevation: supplied DEM | Vertical exaggeration: visual",
        transform=ax.transAxes, color="white", fontsize=7)
    fig.patch.set_facecolor("#101820"); ax.set_facecolor("#101820")
    fig.savefig(OUT / "afghanistan-3d-satellite-terrain.png", bbox_inches="tight", facecolor="#101820")
    plt.close(fig)
    print("Created:")
    print(OUT / "afghanistan-2d-satellite.png")
    print(OUT / "afghanistan-3d-satellite-terrain.png")
    print("DEM CRS:", dem_crs)
    print("Input DEM:", dem_path)

if __name__ == "__main__":
    main()
