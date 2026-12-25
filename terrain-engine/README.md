# GeoVerse Terrain Engine — DEM to Documentary MVP

## Current pipeline
The project now contains an executable terrain and editorial workflow:
1. `episode_pack.py` validates an episode JSON and creates English SRT subtitles, a source/data manifest and production notes.
2. `build_terrain.py` converts a georeferenced GeoTIFF DEM into a Blender OBJ terrain mesh.
3. `blender_scene.py` imports the mesh, animates an oblique camera flyover and renders H.264 MP4.
4. `quality_check.py` checks the resulting MP4 with FFprobe.
5. `run_episode.py` orchestrates these steps.

## Requirements
- Python 3.10+
- Blender 3.6+ (Blender 4.x recommended)
- FFmpeg/FFprobe
- A legally reusable, projected DEM GeoTIFF
- Python packages in requirements.txt

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Create an episode
Copy `episode-template.json` and edit the episode metadata, scenes, narration, subtitles and sources. The sample text is a starter script, not a fully researched documentary. Add source URLs, licenses, data dates, CRS and vertical datum before production.

Build the editorial package only:
```bash
python episode_pack.py episode-template.json --out output/hindu-kush
```

Then build the full pipeline after setting a valid local DEM path in the JSON:
```bash
python run_episode.py episode-template.json --out output/hindu-kush --max-size 200 --seconds 12 --fps 25 --resolution 1920
```

If Blender is not on PATH, pass its executable using `--blender "C:\\Program Files\\Blender Foundation\\Blender 4.2\\blender.exe"`.

## Important limitations
- The current Blender scene renders a DEM mesh flyover and title. It does not yet drape satellite imagery or generate contour lines, route overlays or geographically anchored labels.
- Dari narration is supplied as text in the project; speech synthesis/audio mixing is not yet implemented.
- English SRT subtitles are generated from scene-level subtitle text. Timing is scene-level, not word-level.
- The sample episode has no cited sources and must not be published as a researched factual documentary without completing its references and review.
- The pipeline has not been run against a user-provided DEM or Blender runtime in this repository session. GitHub Actions performs Python syntax checks only; it does not prove a successful 3D render.

## Data integrity and publication
Use a documented DEM product with known CRS, pixel size, vertical datum, acquisition date and license. Confirm units, inspect NoData edges, reproject geographic-degree rasters, and disclose vertical exaggeration. Keep source URLs, access dates, licenses, claims and processing steps in the manifest. Human approval is required before upload.

## Storage
Keep DEMs, meshes, Blender files and rendered MP4s out of Git. The repository stores code and reusable templates only. No paid API is required.
