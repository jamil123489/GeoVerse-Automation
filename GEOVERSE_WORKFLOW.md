# GeoVerse Channel Workflow

Channel: GeoVerse (@GeoVerse12)
Language: English
Formats: Shorts and long-form
Topics: Mixed geography / GIS / maps / Earth observation / documentary explainers

## Workflow Steps

1. **Source Research** — Gather accurate, up-to-date sources; verify facts against authoritative references.
2. **Script** — Write a concise English script; include hooks, clear structure, and citations for all claims.
3. **Map / Visual Creation** — Produce maps, diagrams, and visuals relevant to the topic; ensure cartographic accuracy and proper attribution.
4. **Narration / Captions** — Record narration; generate and review captions/subtitles for accessibility.
5. **Factual and Copyright Review** — Fact-check every claim; confirm all media, images, footage, and music are properly licensed or original.
6. **Export Metadata** — Prepare title, description, tags, thumbnail, and end screens; optimize for Shorts and long-form formats.
7. **Owner Approval** — Submit final export to the channel owner for review and explicit approval before any upload.
8. **Private / Unlisted Test Upload** — Upload as private or unlisted; verify playback, captions, metadata, and formatting before any public release.

## Publishing and Security Notes

- **Direct YouTube publishing** requires a separate **YouTube Data API v3 OAuth integration**; this repository does not automate direct publishing.
- **Secrets must never be committed** to the repository. Use environment variables or a secrets manager; add sensitive files to `.gitignore`.
- **The Studio should remain localhost-only.** Do not expose the Studio to external networks in production or development setups.
