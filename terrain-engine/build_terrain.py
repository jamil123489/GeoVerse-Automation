#!/usr/bin/env python3
"""Convert a georeferenced DEM GeoTIFF into a Blender-ready terrain mesh."""
import argparse, json, math
from pathlib import Path
import numpy as np
import rasterio
from rasterio.fill import fillnodata


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dem", type=Path)
    p.add_argument("--out", type=Path, default=Path("output/terrain"))
    p.add_argument("--max-size", type=int, default=220)
    p.add_argument("--vertical-exaggeration", type=float, default=1.0)
    p.add_argument("--title", default="GEOVERSE TERRAIN")
    a = p.parse_args()
    if not 16 <= a.max_size <= 1000:
        p.error("--max-size must be between 16 and 1000")
    if a.vertical_exaggeration <= 0:
        p.error("--vertical-exaggeration must be positive")
    a.out.mkdir(parents=True, exist_ok=True)
    with rasterio.open(a.dem) as src:
        if src.crs is None:
            raise SystemExit("ERROR: DEM has no CRS.")
        band = src.read(1, masked=True).astype("float32")
        arr = band.filled(np.nan)
        valid = np.isfinite(arr)
        if valid.sum() < 16:
            raise SystemExit("ERROR: DEM has too few valid cells.")
        if not valid.all():
            arr = fillnodata(np.where(valid, arr, 0).astype("float32"),
                             mask=valid.astype("uint8"), max_search_distance=100)
        h, w = arr.shape
        scale = min(1.0, a.max_size / max(h, w))
        nh = max(16, int(round(h * scale)))
        nw = max(16, int(round(w * scale)))
        rows = np.linspace(0, h - 1, nh).astype(int)
        cols = np.linspace(0, w - 1, nw).astype(int)
        z = arr[np.ix_(rows, cols)].astype(float)
        if not np.isfinite(z).all():
            raise SystemExit("ERROR: NoData remains; crop DEM to valid coverage.")
        dx = max(math.hypot(src.transform.a, src.transform.d) * (w - 1) / max(1, nw - 1), 0.01)
        dy = max(math.hypot(src.transform.b, src.transform.e) * (h - 1) / max(1, nh - 1), 0.01)
        zmin, zmax = float(z.min()), float(z.max())
        zmid = (zmin + zmax) / 2
        width = max((nw - 1) * dx, 1.0)
        depth = max((nh - 1) * dy, 1.0)
        horiz = max(width, depth)
        sx, sy = width / horiz * 100.0, depth / horiz * 100.0
        zscale = 100.0 / horiz * a.vertical_exaggeration
        obj = a.out / "terrain.obj"
        with obj.open("w", encoding="utf-8") as f:
            f.write("# GeoVerse DEM-derived terrain mesh\n")
            for r in range(nh):
                y = (0.5 - r / (nh - 1)) * sy
                for c in range(nw):
                    x = (c / (nw - 1) - 0.5) * sx
                    zz = (z[r, c] - zmid) * zscale
                    f.write(f"v {x:.5f} {y:.5f} {zz:.5f}\n")
            for r in range(nh - 1):
                for c in range(nw - 1):
                    i = r * nw + c + 1
                    f.write(f"f {i} {i+1} {i+nw+1} {i+nw}\n")
        meta = {
            "title": a.title, "source_dem": str(a.dem), "crs": str(src.crs),
            "width_pixels": int(src.width), "height_pixels": int(src.height),
            "mesh_columns": int(nw), "mesh_rows": int(nh),
            "elevation_min": zmin, "elevation_max": zmax,
            "elevation_midpoint": zmid, "z_scale": zscale,
            "vertical_exaggeration": a.vertical_exaggeration,
            "scene_width": sx, "scene_depth": sy,
            "scene_height": (zmax - zmin) * zscale,
            "bounds": list(src.bounds), "transform": list(src.transform)[:6],
            "warning": "Verify CRS, horizontal units, vertical units/datum, NoData treatment and license before publication."
        }
        (a.out / "terrain-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Created", obj, "and", a.out / "terrain-metadata.json")


if __name__ == "__main__":
    main()
