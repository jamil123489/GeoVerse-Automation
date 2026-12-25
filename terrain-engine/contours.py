#!/usr/bin/env python3
"""Extract georeferenced contour lines from a DEM GeoTIFF as GeoJSON."""
import argparse, json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import xy
from skimage.measure import find_contours


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dem", type=Path)
    p.add_argument("--out", type=Path, default=Path("output/contours.geojson"))
    p.add_argument("--interval", type=float, default=200.0, help="Contour interval in DEM vertical units")
    p.add_argument("--max-size", type=int, default=1200)
    a = p.parse_args()
    if a.interval <= 0 or a.max_size < 32:
        p.error("--interval must be positive and --max-size at least 32")
    with rasterio.open(a.dem) as src:
        if src.crs is None:
            raise SystemExit("DEM has no CRS")
        data = src.read(1, masked=True).astype("float64")
        arr = data.filled(np.nan)
        h, w = arr.shape
        scale = min(1.0, a.max_size / max(h, w))
        rows = np.linspace(0, h - 1, max(2, round(h * scale))).astype(int)
        cols = np.linspace(0, w - 1, max(2, round(w * scale))).astype(int)
        sample = arr[np.ix_(rows, cols)]
        valid = sample[np.isfinite(sample)]
        if valid.size < 4:
            raise SystemExit("DEM has insufficient valid elevation cells")
        first = np.ceil(valid.min() / a.interval) * a.interval
        levels = np.arange(first, valid.max(), a.interval)
        features = []
        for level in levels:
            for line in find_contours(sample, float(level), mask=np.isfinite(sample)):
                if len(line) < 2:
                    continue
                coords = []
                for rr, cc in line:
                    source_row = rows[0] + rr * (rows[-1] - rows[0]) / max(1, len(rows) - 1)
                    source_col = cols[0] + cc * (cols[-1] - cols[0]) / max(1, len(cols) - 1)
                    x, y = xy(src.transform, source_row, source_col, offset="center")
                    coords.append([float(x), float(y)])
                if len(coords) >= 2:
                    features.append({"type": "Feature", "properties": {"elevation": float(level), "unit": "DEM vertical units"}, "geometry": {"type": "LineString", "coordinates": coords}})
        collection = {"type": "FeatureCollection", "name": "GeoVerse DEM contours", "crs": {"type": "name", "properties": {"name": str(src.crs)}}, "features": features}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(collection, indent=2), encoding="utf-8")
    print(f"Wrote {len(features)} contour features to {a.out} (CRS: {src.crs})")


if __name__ == "__main__":
    main()
