# Afghanistan Borders Documentary — Historical Source Register

Status: research baseline for the 15-minute GeoVerse documentary.
Editorial rule: this register is not a substitute for inspecting and georeferencing each original map. No boundary geometry may be presented as surveyed fact unless its source, date, scale and uncertainty are recorded.

## 1. Primary cartographic sources

| ID | Source | Date / coverage | Permitted visual use | Cautions |
|---|---|---|---|---|
| MAP-1885-LOC | Library of Congress, *Military Map of Afghanistan Compiled from the Latest Russian and British Official Surveys with Reference to the Anglo-Russian Dispute* — https://www.loc.gov/item/2021668602/ | 1885 | Scanned historical map as a dated map plate; potential georeferencing reference after control-point review | Shows an 1885 snapshot, not today's boundaries. LOC notes the Persia/Afghanistan frontier continued to be delimited until 1935 and the Durand Line was not yet established on this map. |
| MAP-1885-COLTON | Library of Congress, *Central Asia: Afghanistan and her relation to British and Russian territories* — referenced in https://blogs.loc.gov/maps/2019/07/the-great-game-and-the-boundaries-of-afghanistan/ | 1885 | Historical map plate and contextual comparison | Do not digitize linework without checking the original scan, legend and map scale. |
| MAP-1893-LOC | Library of Congress, *Afghanistan, Beloochistan, etc.*, Hunt & Easton — referenced in the LOC Great Game article above | 1893, before the Durand boundary was delineated | Before/after map comparison, with explicit publication date | It predates the 1893 agreement's later field demarcation. |
| MAP-DURAND-ANNEX | Map annexed to the 12 November 1893 agreement; primary text reproduced at https://en.wikisource.org/wiki/Durand_Line_Agreement and https://nhftb.org/book/15835/read | 1893 | Show the agreement's own map as a document, if a legible original scan can be sourced | Do not replace the annex with a modern generalized polyline. Verify scan provenance and map scale. |

## 2. Scholarly and documentary sources

| ID | Source | Claims supported | Production use |
|---|---|---|---|
| SRC-IRANICA | Daniel Balland, *Boundaries III. Boundaries of Afghanistan*, Encyclopaedia Iranica — https://www.iranicaonline.org/articles/boundaries-iii/ | Durand agreement date; territorial clauses; four sectors; boundary commissions; much of the field demarcation from 1894 to 1896; later protocols and unresolved details | Main chronology and caveats for the eastern/southern frontier |
| SRC-LOC-GG | Library of Congress, *The Great Game and the Boundaries of Afghanistan* — https://blogs.loc.gov/maps/2019/07/the-great-game-and-the-boundaries-of-afghanistan/ | 1885 Anglo-Russian Boundary Commission; northern frontier; 1893 Durand agreement; 1919 foreign-policy independence; historic map references | Chapter structure and primary-map discovery |
| SRC-CAMBRIDGE-1919 | Nazif Shahrani, *Afghanistan to 1919*, The New Cambridge History of Islam — https://www.cambridge.org/core/books/abs/new-cambridge-history-of-islam/afghanistan-to-1919/6EBA751C7419059B816B5438670FC05E | Afghanistan as a territorially defined buffer state with its current boundaries taking shape in the last two decades of the nineteenth century | Context for state formation; do not reduce the process to one treaty |
| SRC-CAMBRIDGE-CARTO | *Imperial Cartography and National Mapping in Afghanistan*, International Journal of Middle East Studies — https://www.cambridge.org/core/journals/international-journal-of-middle-east-studies/article/imperial-cartography-and-national-mapping-in-afghanistan/051C28304DABDADD350436F505867F39 | Imperial surveying, cartographic practice and the role of successive frontier-making processes | GIS/cartography explainer and historical mapping context |
| SRC-DURAND-PRIMARY | *Durand Line Agreement*, 12 November 1893 — https://en.wikisource.org/wiki/Durand_Line_Agreement | Primary agreement text and its language on the frontier and spheres of influence | Quote only short excerpts; explain its historical wording rather than imposing modern legal terminology |
| SRC-EXETER-PAMIR | University of Exeter Special Collections, *The Pamir Commission* — https://specialcollections.exeter.ac.uk/2025/ | Afghan Boundary Commission, 1885–1888, and later 1895 negotiations | Pamir/Wakhan chronology; cross-check against primary documents |

## 3. Verified chronology and visual rules

1. **1747 — Durrani foundation:** show a dated historical map or a clearly labelled, source-derived reconstruction. The extent of an empire or sphere of influence is not the same thing as a modern international boundary. Never use a hand-drawn polygon as an authoritative frontier.
2. **Eighteenth century — changing imperial reach:** use separate dated map plates or documented territorial snapshots. Where the source does not establish a precise line, use a hatched uncertainty zone and a visible “approximate sphere of influence” label.
3. **Nineteenth century — Great Game:** explain Russian expansion in Central Asia and British strategic concerns around India. Keep the political context distinct from the cartographic evidence.
4. **1885 — northern frontier context:** use the LOC 1885 map as a dated source plate. Do not treat a simplified Amu Darya line as a complete surveyed boundary.
5. **1893 — Durand agreement:** show the agreement and its annexed map as historical documents. Clearly distinguish agreement from subsequent field demarcation.
6. **1894–1896 — field demarcation:** animate only segments that can be traced to documented commission maps or protocols. Keep unresolved sections visibly uncertain.
7. **1895 — Pamir/Wakhan arrangements:** distinguish British-Russian spheres and the Afghanistan frontier; do not compress separate agreements into a single undated line.
8. **1919 — foreign-policy independence:** show the political milestone, not an automatic claim that every modern frontier was completed in that year.
9. **1935 — Iran/Afghanistan frontier:** do not show the current western boundary as a fully settled 1919 or 1921 line. The LOC's 1885 map record states that delimitation of this frontier continued until 1935.
10. **Modern reference:** reveal the present-day outline only as a clearly labelled contemporary comparison, separate from all historical layers.

## 4. Mandatory data model for every boundary feature

Each line or polygon used in a rendered scene must have:
- `feature_id`
- `valid_from` and `valid_to` (or an explicitly approximate period)
- `feature_type`: international boundary, negotiated line, sphere of influence, imperial extent, claim, or uncertain zone
- `source_id` and a stable source URL
- original map publication date and map scale, where known
- georeferencing method and GCP/RMS report, if digitized from a scan
- geometry provenance and editor
- confidence class: high / medium / low / illustrative
- a visible on-screen label appropriate to that confidence

A boundary with no source record must not enter the documentary render.

## 5. Required corrections to the current prototype

The existing `video-style-learning/build_afghanistan_history.py` contains hand-authored schematic polygons for Durrani-era stages and manually specified approximate Amu Darya and Durand polylines. These are not verified historical geometries. Keep the current render as a non-publishable prototype only.

Before a public documentary render:
- replace schematic polygons with source-backed historical map plates and/or georeferenced, documented vector layers;
- replace the manually drawn Durand trace with the annexed map and demarcation records, or keep it as a clearly labelled conceptual illustration;
- separate the 1893 agreement from 1894–1896 field demarcation;
- separate 1919 independence from later frontier settlements, including the 1935 Iran frontier;
- add a per-scene source and uncertainty overlay;
- run a historical-map review before rendering the final MP4.

## 6. Rights and attribution

- Preserve Library of Congress item identifiers, titles, dates and item-page links in the production manifest.
- Check the rights/permissions statement for each downloaded scan and record it before commercial publication.
- Preserve basemap provider attribution in the frame and description.
- Do not use third-party map datasets with non-commercial or share-alike restrictions in a monetized master unless their terms have been separately cleared.
- Generated reconstructions must be labelled as reconstructions; they must never be passed off as archival maps.

## 7. Source access log

Research baseline assembled 2026-12-23. Before final publication, verify each cited page and inspect the original high-resolution map image, legend, scale and rights statement. The map plate is evidence for its own publication date, not proof of every boundary claim made by later governments.
