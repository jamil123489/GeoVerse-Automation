# GeoVerse scene design plan

## Visual language
- Palette: charcoal / parchment base, warm gold for a dated historical extent, turquoise for present-day reference boundaries, muted crimson for routes, white for labels.
- Typography: English on-screen chapter headings; Dari male narration remains in the audio track.
- Output target: 1920x1080, 25 fps, 16:9.
- Every historical polygon carries period, source, scale/precision and uncertainty. Present-day borders remain a separate layer.

## Scene sequence for the Afghanistan documentary
1. **Globe arrival (0:00–0:25):** OpenAnimateMyMaps: globe-to-region fly-in, slow orbit, terrain-style relief and a restrained locator glow.
2. **Geographic stage (0:25–1:00):** MapStage story: parchment / atlas look, relief, slow camera moves between Kabul, Kandahar, Herat, Mazar-i-Sharif and Wakhan. This is a modern geographic orientation, not a historical campaign route.
3. **Durrani foundation (1747):** OpenAnimateMyMaps: source-backed historical extent appears as a progressive gold reveal; title "1747 | FOUNDATION OF THE DURRANI STATE". No invented boundary line.
4. **Expansion and contraction (1747–1772 and after):** dated snapshots morph only where source geometry supports it; otherwise use a hatched uncertainty zone and an explanatory note.
5. **19th-century frontier formation:** QGIS-prepared historical map sheets are georeferenced and shown as raster overlays with GCP/scale metadata; border segments reveal in sequence.
6. **Panjdeh / Durand / Wakhan (1885–1895):** split-screen source map + animated line work; disputed or negotiated status is explicitly labeled, not simplified to a single uncontested line.
7. **1919–1921 and modern state:** animate treaty chronology and show modern border as a separate final reference layer.
8. **GIS explainer interlude:** QGIS scene: georeferencing control points, coordinate grid, digitized polygon, topology checks, scale bar, then GNSS/DEM/photogrammetry as modern technologies (not retroactively assigned to 19th-century surveyors).
9. **Final atlas:** pull back to regional terrain, show dated timeline and source credits.

## Role of each integrated tool
- OpenAnimateMyMaps: primary cinematic map engine for globe/region camera moves, progressive historical frontier drawing, animated fills/borders and annotations. Historical frontier geometry must visibly evolve during each dated chapter, not be deferred to the final modern map.
- Satellite-first backgrounds: use an imagery basemap with visible terrain texture and a persistent on-screen source attribution. Keep labels and boundary strokes high-contrast. If imagery retrieval fails, use a relief-style fallback rather than a blank flat map.
- Timeline rule: do not draw the present-day Afghanistan outline over 1747–1895 scenes. Draw the dated historical extent as it expands/contracts; reveal the modern outline only in the 1919–today chapter as a separate reference layer.
- MapStage: reproducible time-based shots, terrain/relief, routes, labels and frame seeking. Its upstream default compliance profile suppresses national/provincial borders for a China-specific publishing context; GeoVerse uses it only for camera, terrain, route and label staging, not as the border authority.
- QGIS 3.40 + QGIS Animation Workbench: georeferencing, digitizing, validation, map composition and optional in-QGIS animation. The plugin supports QGIS 3.x / 3.26+.
- BorderDrift: source-aware historical timeline and uncertainty methodology. Its own README says detailed OpenHistoricalMap coverage is East Asia 1900–1950; other periods/regions rely on approximate Cliopatria year-level shapes. Therefore it is a research cross-check, not an authoritative Afghanistan boundary feed.

## Data governance
- Never copy MapStage showcase videos/images into GeoVerse; its README reserves showcase media separately from MIT code.
- BorderDrift code is MIT, its own data is CC0, but its third-party imports retain separate licenses; CShapes 2.0 is CC BY-NC-SA 4.0 and cannot be used commercially. Do not import that data into a monetized GeoVerse video.
- QGIS Animation Workbench is GPL-2.0; use as an external QGIS plugin rather than embedding its source into the MIT/other code.
- OpenAnimateMyMaps and MapStage code are MIT. Preserve their license files and notices.
