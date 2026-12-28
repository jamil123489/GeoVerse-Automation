#!/usr/bin/env python3
"""Validate a sourced country boundary and export canonical GeoJSON for GeoVerse.

This script never guesses a CRS, repairs geometry silently, or invents boundaries.
Install: python -m pip install geopandas shapely pyproj
"""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import geopandas as gpd
from shapely.geometry import MultiPolygon
from shapely.ops import unary_union
from pyproj import Geod

# Broad plausibility envelope for Afghanistan's present-day national extent.
# These are QA bounds, not a substitute for the source geometry.
QA = {"west": (60.0, 61.5), "east": (74.0, 76.0),
      "south": (28.5, 30.5), "north": (37.5, 39.5)}
AREA_KM2 = (600_000, 700_000)

def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--layer")
    p.add_argument("--output", default="output/geoverse-gis")
    p.add_argument("--source-title", required=True)
    p.add_argument("--source-url", required=True)
    p.add_argument("--source-date", required=True)
    p.add_argument("--licence", required=True)
    p.add_argument("--name-field")
    p.add_argument("--name-value", default="Afghanistan")
    a = p.parse_args()

    src = Path(a.input).expanduser().resolve()
    if not src.is_file():
        fail(f"Input file not found: {src}")
    u = urlparse(a.source_url)
    if u.scheme not in {"http", "https"} or not u.netloc:
        fail("--source-url must be a complete http(s) URL")
    try:
        gdf = gpd.read_file(src, layer=a.layer)
    except Exception as exc:
        fail(f"Could not read source vector: {exc}")
    if gdf.empty:
        fail("Source layer is empty.")
    if gdf.crs is None:
        fail("Source has no declared CRS. Set the correct CRS in QGIS; do not guess.")
    if a.name_field:
        if a.name_field not in gdf.columns:
            fail(f"Name field {a.name_field!r} not found; fields: {list(gdf.columns)}")
        gdf = gdf[gdf[a.name_field].astype(str).str.casefold() == a.name_value.casefold()]
        if gdf.empty:
            fail(f"No feature matched {a.name_value!r}.")
    try:
        gdf = gdf.to_crs("EPSG:4326")
    except Exception as exc:
        fail(f"CRS transformation failed: {exc}")

    geoms = [g for g in gdf.geometry if g is not None and not g.is_empty]
    if not geoms:
        fail("No non-empty geometries.")
    types = sorted({g.geom_type for g in geoms})
    if any(t not in {"Polygon", "MultiPolygon"} for t in types):
        fail(f"Expected Polygon/MultiPolygon, found {types}.")
    invalid = [(i, g) for i, g in enumerate(geoms) if not g.is_valid]
    if invalid:
        fail("Invalid polygon geometry detected. Repair and inspect it in QGIS; no silent auto-repair is allowed.")
    merged = unary_union(geoms)
    if merged.geom_type == "Polygon":
        merged = MultiPolygon([merged])
    if merged.geom_type != "MultiPolygon" or not merged.is_valid:
        fail(f"Union is not a valid MultiPolygon: {merged.geom_type}")

    west, south, east, north = merged.bounds
    checks = {
        "western longitude": QA["west"][0] <= west <= QA["west"][1],
        "eastern longitude": QA["east"][0] <= east <= QA["east"][1],
        "southern latitude": QA["south"][0] <= south <= QA["south"][1],
        "northern latitude": QA["north"][0] <= north <= QA["north"][1],
    }
    failed = [k for k, v in checks.items() if not v]
    if failed:
        fail(f"Afghanistan extent QA failed ({', '.join(failed)}); bbox W,S,E,N={west:.5f},{south:.5f},{east:.5f},{north:.5f}. Check feature selection, CRS and source.")

    area_m2, _ = Geod(ellps="WGS84").geometry_area_perimeter(merged)
    area_km2 = abs(area_m2) / 1_000_000
    warnings = []
    if not AREA_KM2[0] <= area_km2 <= AREA_KM2[1]:
        warnings.append(f"Geodesic area {area_km2:,.0f} km² outside broad QA band {AREA_KM2[0]:,}–{AREA_KM2[1]:,} km²; verify source generalization.")

    out = Path(a.output)
    out.mkdir(parents=True, exist_ok=True)
    geojson = out / "afghanistan_boundary.geojson"
    result = gpd.GeoDataFrame(
        [{"feature": "Afghanistan", "source_title": a.source_title, "source_date": a.source_date}],
        geometry=[merged], crs="EPSG:4326")
    result.to_file(geojson, driver="GeoJSON")
    digest = hashlib.sha256(geojson.read_bytes()).hexdigest()
    manifest = {
        "project": "GeoVerse",
        "dataset_role": "present-day Afghanistan national boundary",
        "source": {"title": a.source_title, "url": a.source_url,
                   "dataset_date": a.source_date, "licence": a.licence},
        "geometry": {"type": merged.geom_type, "crs": "EPSG:4326",
                     "coordinate_order": "longitude, latitude",
                     "bbox_wsen": [west, south, east, north],
                     "geodesic_area_km2": round(area_km2, 2), "valid": bool(merged.is_valid)},
        "qa": {"extent_checks": checks, "warnings": warnings,
               "legal_boundary_certified": False,
               "note": "Plausibility checks do not certify sovereignty, delimitation or demarcation."},
        "export": {"file": geojson.name, "sha256": digest,
                   "created_utc": datetime.now(timezone.utc).isoformat()}
    }
    (out / "geoverse_gis_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"PASS: {geojson}")
    print(f"CRS EPSG:4326 | W,S,E,N: {west:.5f}, {south:.5f}, {east:.5f}, {north:.5f}")
    print(f"Geodesic area: {area_km2:,.0f} km²")
    for warning in warnings:
        print("WARNING:", warning)
    print("SHA-256:", digest)
    print("Human visual/source review remains mandatory.")

if __name__ == "__main__":
    main()
