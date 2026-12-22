# GeoVerse multi-engine integration

## Pinned open-source components
- OpenAnimateMyMaps: `tools/OpenAnimateMyMaps` — https://github.com/bouclem/OpenAnimateMyMaps — MIT — `a7e1c670d77733f183f72804f373674ee018952f`
- MapStage: `tools/MapStage` — https://github.com/hopechen067/MapStage — MIT — `de55c81d1aa3f2ada429a1c3d5eb920a74e4c36a`
- BorderDrift: `tools/BorderDrift` — https://github.com/borderdrift-org/borderdrift — MIT code; data CC0 plus third-party exceptions — `0f13a09d4c8806f871908af1744ffeeb8b6a3a93`
- Concat: `tools/Concat` — https://github.com/jub0t/Concat — AGPL-3.0-or-later; local desktop editor/MCP handoff documented in `docs/CONCAT-INTEGRATION-fa.md`.
- QGIS: external desktop GIS (the user's QGIS 3.40); use the GeoVerse PyQGIS pipeline in `gis/qgis/`.
- QGIS Animation Workbench: https://github.com/timlinux/QGISAnimationWorkbench — GPL-2.0, supports QGIS 3.x / 3.26+; install via QGIS Plugin Manager rather than vendoring its large repository.

## Current implementation status — read before claiming a finished multi-engine render
- **Working and verified:** Git submodules are pinned; CI checks the OpenAnimateMyMaps studio build, MapStage runtime files and QGIS pipeline syntax. The current Afghanistan documentary workflow has successfully rendered an MP4 using the existing Matplotlib renderer.
- **Partially integrated:** the OpenAnimateMyMaps studio is checked out and built in CI, but the current MP4 is **not rendered by OpenAnimateMyMaps**. Its camera/border animation features are the target production engine and still need a real scene import/export adapter.
- **Partially integrated:** MapStage has a story JSON starter and runtime validation; the Afghanistan documentary does not yet consume that story JSON as rendered footage.
- **Available but requires desktop operation:** QGIS pipeline is written for the user's QGIS Python Console; it has not been run against the user's local project layers. Concat is pinned and its local MCP setup is documented, but Concat is not installed/launched on the user's PC and no Concat edit/export has been performed by CI.
- **Research-only:** BorderDrift is a cross-check for historical chronology and uncertainty, not a source-authoritative Afghanistan boundary dataset.

## Setup
```bash
git submodule update --init --recursive
```
MapStage local stage:
```bash
cd tools/MapStage
node mapstage/site/serve.mjs
```
BorderDrift local research atlas:
```bash
cd tools/BorderDrift
npm install
npm run dev
```
OpenAnimateMyMaps:
```bash
cd tools/OpenAnimateMyMaps
npm ci
npm run dev
```
QGIS: open QGIS 3.40, install Animation Workbench from Plugins → Manage and Install Plugins, load source-backed vector/raster layers, then run `gis/qgis/geoverse_qgis_pipeline.py` from the QGIS Python Console.

## Afghanistan-specific integration policy
MapStage's upstream default rules suppress national/provincial border lines for its China-oriented publishing profile. GeoVerse uses MapStage for terrain, route staging, camera choreography, place labels and deterministic frame seeking; use OpenAnimateMyMaps for Afghanistan boundary overlays. Do not inherit the upstream China compliance profile or its China-specific datasets.
BorderDrift is a source-aware reference atlas, not an Afghanistan boundary authority: its README reports detailed OHM coverage for East Asia 1900–1950 and approximate year-by-year Cliopatria shapes elsewhere. Cross-check dates and source notes; digitize Afghanistan-specific boundaries from primary maps and reliable historical references in QGIS.
Never use CShapes 2.0 data in monetized output (CC BY-NC-SA 4.0). Respect BorderDrift's per-dataset credits and MapStage's separate showcase-media restrictions.

## Scene assets
- MapStage story starter: `content/longform/afghanistan-borders/mapstage-story-geographic-overview.json`.
- Visual direction and shot list: `content/longform/afghanistan-borders/multi-engine-scene-plan.md`.
- QGIS export pipeline: `gis/qgis/geoverse_qgis_pipeline.py`.
