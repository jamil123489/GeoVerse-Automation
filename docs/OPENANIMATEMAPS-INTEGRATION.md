# OpenAnimateMyMaps + GeoVerse

GeoVerse vendors the upstream project as a Git submodule:
- Path: tools/OpenAnimateMyMaps
- Upstream: https://github.com/bouclem/OpenAnimateMyMaps
- Pinned commit: a7e1c670d77733f183f72804f373674ee018952f
- License: MIT. Keep the upstream LICENSE and copyright notices.
- Hosted browser studio: https://open-amm.vercel.app

## Division of work
- OpenAnimateMyMaps: MapLibre camera paths (fly/orbit/sweep), tilt/rotation, satellite/dark/light basemaps, animated fills and border-chase effects, annotations, optional Three.js model annotations, timeline editing, and browser-side MP4 export.
- GeoVerse: historical research, Dari male narration, source/citation notes, GIS data preparation, editorial script, and final audio/video assembly.
- QGIS: georeference historical maps, digitize source-backed boundary geometries, validate topology and CRS, then export GeoJSON for map animation.

## Local setup
```bash
git submodule update --init --recursive
cd tools/OpenAnimateMyMaps
npm ci
npm run dev
```
Open http://localhost:3000/studio. Create/import a project in the studio, build the Afghanistan chapter sequence, and export MP4 in the browser. Combine that visual render with the GeoVerse narration using FFmpeg.

## Historical accuracy rule
The upstream History Library explicitly describes its hand-authored empire polygons as coarse approximations. Do not treat those polygons as authoritative Durrani borders. Historical geometry must be digitized from cited maps and carry source, date, scale, CRS, and uncertainty notes. Current Afghanistan boundaries must be a separate comparison layer.

## Target look
16:9, 1920x1080, 25 fps; English animated chapter titles; Dari male narration; satellite/terrain-style establishing shots; smooth fly/orbit/sweep camera moves; progressive border reveals; glowing border-chase; restrained location callouts and GIS overlays. Pitch/rotation and 3D annotations are supported; true terrain elevation requires an elevation-enabled data source and must be tested separately.
