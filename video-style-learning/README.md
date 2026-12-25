# GeoVerse Video Style Studio (MVP)

A local, open-source starter system for extracting measurable visual characteristics from a reference video and reusing an editable profile when assembling new, original videos.

## GeoVerse 3D terrain documentary target

The visual target for GeoVerse is now documented in [the 3D Terrain Documentary Engine specification](../docs/GEOVERSE_TERRAIN_DOCUMENTARY_ENGINE-fa.md), with an editable profile at [profiles/terrain-documentary.json](profiles/terrain-documentary.json).

The reference style is a photorealistic 3D terrain flyover: oblique aerial camera movement across real landforms, DEM-derived contour lines, a verified highlighted route or feature, and restrained geographic labels. Do not copy the reference video's branding or watermark. GeoVerse narration is Dari; subtitles, titles, descriptions and map labels are English.

**Important implementation status:** the current `render.py` is still a simple supplied-image sequence renderer. The terrain profile and specification define the target; they do not mean the complete 3D terrain renderer is already implemented. Follow the staged roadmap in the specification, beginning with a real DEM-to-terrain proof of concept.

## Executable 3D terrain engine (new MVP)\n\nThe first DEM-to-3D implementation is now available in [terrain-engine](../terrain-engine/README.md). It converts a georeferenced GeoTIFF DEM into a Blender-ready mesh, creates a keyframed aerial camera move, and renders an H.264 MP4. This is an executable proof of concept; satellite draping, verified overlays, contours, narration, subtitles and episode source dossiers remain future work.\n\n## Requirements
- Python 3.10+
- FFmpeg (includes ffprobe)
- Windows, macOS or Linux

## Install
```bash
cd video-style-learning
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run the local Studio
```bash
streamlit run app.py
```
Open the local address printed by Streamlit. Upload an authorized MP4/MOV/MKV/WEBM reference, analyze it, review the profile and save it locally.

## Command-line analysis
```bash
python analyze.py path/to/reference.mp4 --out output/reference-analysis
```
Creates `style-profile.json` and sampled frame thumbnails. It measures video metadata, approximate aspect ratio, sampled-frame median RGB, brightness and contrast. Narrative structure, exact transitions, typography, motion and audio characteristics still need human review.

## Render a first draft
Put original or properly licensed images in a folder, then run:
```bash
python render.py --profile output/reference-analysis/style-profile.json --images path/to/topic-images --title "A new GeoVerse topic" --output output/draft.mp4
```
This MVP creates a basic image sequence at the profile's aspect ratio. It does not yet generate maps, narration, captions, music, or sophisticated transitions.

## Privacy and GitHub
Reference video files and generated media should remain on your local computer and must not be committed to Git. GitHub stores source code and approved style-profile templates only. Keep the Studio on localhost; do not expose it publicly without authentication and secure deployment.

## Next engineering stages
1. Add scene-cut detection and a timeline preview.
2. Add transcription/caption analysis with a local speech model.
3. Add reusable map animation templates (QGIS/Python/FFmpeg).
4. Add script/storyboard generation with source citations and factual review.
5. Add caption rendering, narration, licensed music ducking and quality checks.
6. Implement the 3D terrain pipeline: DEM validation, terrain mesh, material/texture, lighting, keyframed camera flyover, contours, feature callouts and automated source/QA manifests.
7. Connect only to the existing private YouTube upload workflow after OAuth setup and owner approval.

A single reference video does not train a new generative model. This MVP extracts a reusable profile; multiple authorized examples and iterative corrections improve consistency.
