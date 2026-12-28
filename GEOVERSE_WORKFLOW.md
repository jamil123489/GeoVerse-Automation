# GeoVerse Channel Workflow

Channel: GeoVerse (@GeoVerse12)
Narration: Dari (Afghan Persian); subtitles, titles, descriptions, map labels and thumbnails: English
Formats: Shorts and long-form
Topics: Mixed geography / GIS / maps / Earth observation / documentary explainers

## Workflow Steps

1. **Source Research** — Gather accurate, up-to-date sources; verify facts against authoritative references.
2. **Script** — Write a natural Dari narration script; provide reviewed English subtitles and citations for all factual claims.
3. **GIS Source and Validation** — For factual maps, load a dated and licensed boundary/dataset in QGIS, verify its CRS and geometry, export GeoJSON/GeoPackage, and run `gis/geoverse_hybrid/validate_boundary.py`. Keep the generated manifest with the map assets. The validation workflow is available at `.github/workflows/geoverse-gis-validation.yml`.
4. **Map / Visual Creation** — QGIS owns geographic geometry; Blender owns 3D terrain and camera animation; Gemini may plan shots and create atmospheric material, but must not redraw or alter map geometry. Composite the original GIS map over generated footage if the video model changes boundaries or labels. See `gis/geoverse_hybrid/README-fa.md` and `prompts/GEOVERSE_GEMINI_GIS_LOCK.md`.
5. **Narration / Captions** — Record narration; generate and review captions/subtitles for accessibility.
6. **Factual and Copyright Review** — Fact-check every claim; confirm all media, images, footage, and music are properly licensed or original.
7. **Export Metadata** — Prepare title, description, tags, thumbnail, and end screens; optimize for Shorts and long-form formats.
8. **Owner Approval** — Submit final export to the channel owner for review and explicit approval before any upload.
9. **Private Test Upload** — Upload the reviewed export as private through GitHub Actions; verify playback, captions, metadata and formatting before any public release.

## Publishing and Security Notes

- **Private YouTube upload** is automated through .github/workflows/youtube-upload.yml and scripts/youtube-upload.mjs. It requires YouTube Data API v3 OAuth secrets in GitHub Actions. The workflow intentionally does not publish publicly.
- **Secrets must never be committed** to the repository. Use environment variables or a secrets manager; add sensitive files to `.gitignore`.
- **The Studio should remain localhost-only.** Do not expose it to external networks in production or development setups.
- EPSG:4326 is the output coordinate reference system, not proof that a source boundary is legally authoritative or correctly delimited.
- Historical boundaries must be stored as separate, date-specific layers with documented sources and uncertainty. Never reuse a current boundary as a historical boundary.

## Audience intelligence
- Import video-level YouTube Studio exports into data/youtube-analytics.csv.
- Run python3 scripts/audience_insights.py or the scheduled GitHub Actions workflow.
- The report compares CTR, retention, subscriber conversion, engagement and views. It does not invent audience preferences when no data is present.
- Topic hypotheses are tracked in data/topic-backlog.csv; validate them against actual channel performance.
