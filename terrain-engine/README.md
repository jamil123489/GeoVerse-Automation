# GeoVerse Terrain Engine — DEM to 3D Flyover (MVP)

This is the first executable terrain-rendering component for GeoVerse. It converts a real georeferenced elevation raster (GeoTIFF DEM) into a terrain mesh, then uses Blender to animate an oblique camera flyover and render an MP4.

## Included
- Reads a DEM GeoTIFF and requires a declared CRS.
- Resamples the raster to a controllable mesh size.
- Fills small NoData gaps and records CRS, bounds, elevation range and vertical exaggeration.
- Builds a terrain mesh directly from elevation values.
- Animates a three-keyframe camera in Blender and renders a 16:9 H.264 MP4.
- Saves an editable Blender project beside the MP4.

## Not included yet
This is a proof of concept, not a complete documentary studio. Satellite texture draping, verified vector routes, contour overlays, geographic callouts, Dari narration, English subtitles and episode source dossiers are future modules.

## Requirements
- Python 3.10+
- Blender 3.6+ (Blender 4.x recommended)
- A projected DEM GeoTIFF; a metric CRS is recommended.
- Python packages in requirements.txt

Install:
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run
Use a legally reusable DEM stored locally. Do not commit large DEMs or rendered media to Git.
```bash
python build_terrain.py path/to/dem.tif --out output/hindu-kush --max-size 200 --vertical-exaggeration 1.15 --title "HINDU KUSH"
blender -b -P blender_scene.py -- --mesh output/hindu-kush/terrain.obj --metadata output/hindu-kush/terrain-metadata.json --output output/hindu-kush/flyover.mp4 --seconds 12 --fps 25
```

On Windows, if Blender is not on PATH, call its full executable path.

## Data quality controls
1. Use a documented DEM with known horizontal CRS, vertical datum, pixel size, acquisition date and license.
2. Confirm elevation units; the script preserves source numeric elevations and assumes no unit conversion.
3. Reproject geographic-degree rasters to a suitable projected CRS before production.
4. Inspect NoData edges and interpolation; processing does not validate the source DEM.
5. Use vertical exaggeration 1.0 unless a different value is disclosed.
6. Verify all route and feature overlays against authoritative vector data before adding them.
7. Save source URL, access date, license, processing steps and claims per episode.

## First test
Use a small clipped DEM around a known Hindu Kush area. Render first at max-size 120 and 720p, then increase mesh density and output resolution. The title alone does not verify geographic extent.

## Troubleshooting
- Missing CRS: obtain a properly georeferenced DEM; do not guess coordinates.
- Heavy mesh: lower max-size.
- Flat terrain: inspect elevation range and vertical units.
- OBJ import failure: use Blender 3.6+.
- Slow render: lower resolution, duration and mesh size.

The workflow uses Python, Rasterio, NumPy and Blender. No paid API is required. Source code belongs in GitHub; DEMs, meshes, .blend files and MP4 renders stay local or in separately managed storage.
