# GeoVerse Geography Production

This folder is the home for geography-first episodes. The production-kit generator is intentionally dependency-free:

```bash
python tools/geoverse_geo/prepare_episode.py --topic "Why Afghanistan Is a Mountain Crossroads" --format both
```

It creates a research ledger, asset/licence ledger, shot list, Dari narration draft, English subtitle draft and a format manifest. It does not claim to render a video.

## Format targets

- Shorts: 9:16, 25–45 seconds, one question, immediate map-based hook.
- Long-form: 16:9, 6–10 minutes, one central question and a clear evidence-led narrative.
- Default language policy: Dari narration; English subtitles, titles, descriptions, labels and thumbnail text.

## Free/open-source production stack

- QGIS + GeoPandas: accurate geographic data, maps and spatial analysis.
- Blender: 3D terrain, camera paths and compositing.
- Manim Community: diagrams, scale comparisons and explanatory animation.
- FFmpeg/ffprobe: assembly, encoding and technical validation.
- Natural Earth, NASA Earthdata, USGS and appropriately licensed OpenStreetMap data: source datasets, subject to each dataset's terms.

Do not assume all web imagery or map tiles are reusable. Record source URL, creator, licence and attribution in the asset ledger. Prefer original maps and animations made from openly licensed data.

## Rendering

Use the repository's existing Studio/CLI and rendering components after research and storyboard approval. For a local zero-paid-services episode, use original graphics, open datasets and locally recorded narration. AI agents, cloud TTS, generated video and some image providers may require paid accounts; leave them disabled unless explicitly approved.
