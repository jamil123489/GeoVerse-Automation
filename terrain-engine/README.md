# GeoVerse Terrain Engine — Open-source documentary pipeline

A local-first, no-paid-API production pipeline for map-led geography documentaries. GitHub stores source code and episode templates; large DEMs, working files and rendered video stay on your machine or your own storage.

## Pipeline

1. `episode_pack.py` validates episode JSON and creates English SRT subtitles, a source manifest and production notes.
2. `build_terrain.py` converts a georeferenced GeoTIFF DEM into a Blender OBJ mesh.
3. `contours.py` extracts elevation contour lines and writes a georeferenced GeoJSON file.
4. `blender_scene.py` animates an oblique camera flyover and renders H.264 MP4.
5. `media_finish.py` optionally muxes recorded narration and licensed music, and can burn English subtitles.
6. `quality_check.py` inspects the final MP4 with FFprobe.
7. `youtube_package.py` creates a draft title, description, tags and source list.
8. `run_episode.py` orchestrates the pipeline.

## Requirements

- Python 3.10+
- Blender 3.6+ (Blender 4.x recommended)
- FFmpeg/FFprobe
- A legally reusable projected DEM GeoTIFF (known horizontal CRS, vertical units/datum and license)
- Python packages in `requirements.txt`

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Quick start

Copy `episode-template.json` to a new episode JSON. Set `assets.dem_path` to a real local DEM path, and complete its source URL, license, access date, horizontal CRS and vertical datum. Edit scene narration in Dari and subtitles in English.

Editorial package only:
```bash
python episode_pack.py episode-template.json --out output/hindu-kush
python youtube_package.py episode-template.json --out output/hindu-kush/youtube
```

Full terrain documentary:
```bash
python run_episode.py episode-template.json --out output/hindu-kush --max-size 220 --contour-interval 200 --seconds 20 --fps 25 --resolution 1920
```

With a recorded Dari narration and licensed music:
```bash
python run_episode.py episode-template.json --out output/hindu-kush --narration audio/narration.wav --music audio/music-bed.mp3 --burn-subtitles
```

If Blender is not on PATH, use `--blender "C:\\Program Files\\Blender Foundation\\Blender 4.2\\blender.exe"`. Run commands from this directory so script paths resolve.

## Outputs

- `terrain/terrain.obj` and `terrain/terrain-metadata.json`
- `terrain/contours.geojson` (source DEM CRS; coordinates are not automatically reprojected to WGS84)
- `geoverse-flyover.mp4` (silent render) and `geoverse-final.mp4` when finishing options are used
- `subtitles-en.srt`, `source-manifest.json`, `production-notes.md`
- `youtube/youtube-metadata.json` and `youtube/youtube-description.txt`

## Tests

```bash
pip install -r requirements.txt
pip install pytest
pytest -q
```

GitHub Actions runs syntax compilation, package validation and synthetic-DEM tests. This CI does not render Blender video.

## Accuracy, licensing and publication

- Use a documented DEM with known pixel size, horizontal CRS, vertical units/datum, acquisition date and license. Reproject geographic-degree rasters to a suitable projected CRS before interpreting mesh scale.
- Contour interval uses the DEM's vertical units; the GeoJSON records those units generically because the source metadata may not define metres.
- NoData interpolation can affect terrain near gaps; inspect the result and crop or repair problematic areas.
- Contour GeoJSON is also projected back through the source DEM affine transform and drawn as elevation lines on the Blender terrain. Satellite imagery draping and geographically anchored labels/routes are not yet implemented.
- The current renderer creates a terrain flyover and title, not a fully composited documentary. Add recorded narration and licensed music with the optional finishing stage. Speech synthesis is not included.
- Subtitles are scene-timed, not word-timed. Burned subtitle rendering requires FFmpeg's subtitles filter and a compatible subtitle renderer (typically libass).
- The sample Hindu Kush script is a starter template, not a researched or source-verified documentary. Add and verify sources for factual claims before publication.
- Review geographic claims, spelling, licenses, audio rights, map extent and final render manually. The publishing package is a draft and does not upload to YouTube.

## Storage

Do not commit DEMs, OBJ meshes, Blender files, WAV/MP3 audio or MP4 renders to Git. Keep these in local storage or a storage service you control. No paid API is required.
