# GeoVerse Channel Workflow

Channel: GeoVerse (@GeoVerse12)
Narration: Dari (Afghan Persian); subtitles, titles, descriptions, map labels and thumbnails: English
Formats: Shorts and long-form
Topics: Mixed geography / GIS / maps / Earth observation / documentary explainers

## Workflow Steps

1. **Source Research** — Gather accurate, up-to-date sources; verify facts against authoritative references.
2. **Script** — Write a natural Dari narration script; provide reviewed English subtitles and citations for all factual claims.
3. **Map / Visual Creation** — Produce maps, diagrams, and visuals relevant to the topic; ensure cartographic accuracy and proper attribution.
4. **Narration / Captions** — Record narration; generate and review captions/subtitles for accessibility.
5. **Factual and Copyright Review** — Fact-check every claim; confirm all media, images, footage, and music are properly licensed or original.
6. **Export Metadata** — Prepare title, description, tags, thumbnail, and end screens; optimize for Shorts and long-form formats.
7. **Owner Approval** — Submit final export to the channel owner for review and explicit approval before any upload.
8. **Private Test Upload** — Upload the reviewed export as private through GitHub Actions; verify playback, captions, metadata and formatting before any public release.

## Publishing and Security Notes

- **Private YouTube upload** is automated through .github/workflows/youtube-upload.yml and scripts/youtube-upload.mjs. It requires YouTube Data API v3 OAuth secrets in GitHub Actions. The workflow intentionally does not publish publicly.
- **Secrets must never be committed** to the repository. Use environment variables or a secrets manager; add sensitive files to `.gitignore`.
- **The Studio should remain localhost-only.** Do not expose the Studio to external networks in production or development setups.


## Audience intelligence
- Import video-level YouTube Studio exports into data/youtube-analytics.csv.
- Run python3 scripts/audience_insights.py or the scheduled GitHub Actions workflow.
- The report compares CTR, retention, subscriber conversion, engagement and views. It does not invent audience preferences when no data is present.
- Topic hypotheses are tracked in data/topic-backlog.csv; validate them against actual channel performance.
