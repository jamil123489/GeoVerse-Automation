# GeoVerse Channel Growth System

This document defines the operating system for **GeoVerse (@GeoVerse12)**. It is designed to run from this GitHub repository with open-source tools and GitHub Actions.

## Channel positioning

**Promise:** Make the Earth easier to understand through maps, GIS, satellite imagery and concise geography documentaries.

**Narration:** Dari (Afghan Persian). **Subtitles, titles, descriptions, map labels and thumbnail text:** English.
**Formats:** YouTube Shorts and long-form.
**Editorial mix:** Geography stories, GIS explainers, map-based comparisons, Earth observation and visual documentaries.

### Content pillars

1. **Map stories (30%)** — borders, cities, routes, population patterns, unusual geography and spatial comparisons.
2. **Earth from above (25%)** — satellite imagery, land cover, climate signals, disasters and environmental change.
3. **GIS explained (25%)** — QGIS, remote sensing, cartography, geospatial data and practical workflows.
4. **Geography mysteries & explainers (20%)** — surprising but verifiable questions, historical geography and physical processes.

These are initial editorial hypotheses, not proven audience preferences. The analytics workflow will revise the mix after real YouTube Studio data is imported.

## Sustainable publishing cadence

Start with **2 Shorts + 1 long-form video each week** for six weeks. If quality or research time suffers, reduce cadence rather than publish weak videos.

- Tuesday: Short (one striking map fact; 25–45 seconds).
- Thursday: Short (a visual question or before/after comparison; 25–45 seconds).
- Saturday: Long-form (6–10 minutes; one clear question and a visual narrative).

Review the first six weeks before increasing output. Do not promise virality or subscriber targets.

## Audience-first topic selection

Every proposed video must have:
- one clear viewer question;
- a specific audience benefit or curiosity gap;
- reliable primary sources;
- a visual proof element (map, satellite image, chart, animation or field data);
- a title promise that the video actually fulfils;
- a distinct angle from recent GeoVerse uploads.

Use `data/topic-backlog.csv` as a hypothesis queue. Use `data/youtube-analytics.csv` for actual channel results. Run `python3 scripts/audience_insights.py` to create a report. The scoring prioritizes retention, CTR, subscriber conversion and engagement; raw views alone do not define success.

**Important:** Until actual analytics are imported, the report must say that audience preferences are unknown. Never invent viewer demographics, interests or performance.

## Production standard

### Shorts (9:16)
1. First 1–2 seconds: show the map/result and ask a precise question.
2. One idea only; no long channel intro.
3. Use a moving map, satellite comparison, animated labels or a simple data visualization.
4. Narration must add context rather than read every label.
5. Captions must be corrected manually; keep text inside safe margins.
6. End with a meaningful question or a reason to watch the related long video.

### Long-form (16:9)
1. Open with the central question and visual payoff.
2. Establish location, scale and context.
3. Explain the evidence in a logical sequence.
4. Include source attribution on screen and in the description.
5. Use maps and graphics to explain, not decorate.
6. Close with the answer and a related next question.

### Quality gates (must pass before upload)
- Factual: all numerical and geographic claims trace to a source.
- Cartographic: projection, scale, legend, labels and boundaries are appropriate.
- Visual: no unreadable labels, accidental clipping or misleading map colours.
- Audio: intelligible voice, balanced levels, no unlicensed music.
- Accessibility: reviewed captions and meaningful on-screen text.
- Rights: every asset is original, public domain, or used under a compatible licence with attribution where required.
- Packaging: title, thumbnail and opening seconds communicate the same promise.
- Technical: correct aspect ratio, frame rate, resolution and audio/video playback.
- Human approval: owner reviews the final video and metadata.

## Open-source production stack

Use tools according to the job; no single tool is mandatory for every episode.

| Need | Open-source option | Use |
|---|---|---|
| GIS maps and spatial analysis | QGIS | Accurate maps, layouts and geospatial analysis |
| 3D terrain / scenes | Blender | Terrain, camera animation and 3D visual storytelling |
| Mathematical / data animation | Manim Community | Animated diagrams, graphs and concepts |
| Video composition | Remotion (MIT core) or existing AI Video Factory vector mode | Timelines, captions, reusable motion graphics |
| Video encoding and QA | FFmpeg / ffprobe | Render, transcode and technical checks |
| Data download / metadata | Python standard library, GeoPandas where needed | Reproducible data preparation |
| Public geographic data | Natural Earth, OpenStreetMap, NASA Earthdata, USGS | Source material subject to each dataset's terms |

Open-source software does not make every downloaded image, map tile, dataset, soundtrack or video free of copyright restrictions. Check the licence and attribution requirements of each asset.

## What is and is not free

- GitHub Actions can run the workflow within the account's available minutes and storage limits.
- QGIS, Blender, Manim Community and FFmpeg are open-source.
- The existing AI Video Factory fork supports local/vector rendering, but its agent-driven research and some voice/image/video providers require separate services or keys. Do not assume AI narration or generated footage is free.
- A genuinely zero-paid-service episode can use original scripts, open datasets, QGIS/Blender/Manim graphics, locally recorded narration and FFmpeg. This is the default fallback.
- YouTube Data API OAuth is required for direct uploads. YouTube Analytics API access requires additional OAuth scopes or, alternatively, export analytics CSV from YouTube Studio and commit the aggregate file to this repository.

## Weekly operating loop

1. Research candidate questions from authoritative sources.
2. Score each topic against viewer value, novelty, visual potential and source quality.
3. Draft the script and shot list.
4. Produce a rough cut using open tools.
5. Check facts, maps, captions, audio and licences.
6. Owner approves final export and metadata.
7. Upload privately first; verify playback and metadata.
8. Owner explicitly approves public release.
9. Import YouTube Studio analytics weekly and update the next topic decisions.

## Success measures

Review these by format and topic pillar:
- impressions click-through rate (CTR);
- average view duration and average percentage viewed;
- views and returning viewers;
- subscribers gained per 1,000 views;
- likes/comments per 1,000 views;
- Shorts viewed vs swiped away (where available);
- production time per finished minute.

Compare videos of similar format and age. Do not compare a new Short's raw views directly with a long-form video's results.

## Safety and publishing

- Keep OAuth credentials only in GitHub Actions Secrets.
- Keep the Studio bound to localhost; never expose it publicly without authentication.
- Never download or reuse another creator's video without rights.
- The upload workflow remains private-only. Public publishing always requires a separate explicit owner decision.
- Do not use engagement bait, misleading thumbnails, fabricated statistics, or mass-produced near-duplicate videos.


## Upstream open-source projects

Use official project repositories and check their current release and licence before adopting or vendoring code:

- [QGIS](https://github.com/qgis/QGIS) — desktop GIS and cartographic production.
- [Blender](https://github.com/blender/blender) — 3D terrain, camera animation and compositing.
- [Manim Community](https://github.com/ManimCommunity/manim) — mathematical and explanatory animations.
- [FFmpeg](https://github.com/FFmpeg/FFmpeg) — encoding, muxing and technical media checks.
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — metadata and media retrieval for content the channel owns or has permission to use; never use it to bypass copyright or access controls.
- [Natural Earth](https://github.com/nvkelso/natural-earth-vector) — public-domain cartographic datasets; retain dataset attribution and verify dataset notes.
- [OpenStreetMap](https://github.com/openstreetmap) — community geographic data; ODbL attribution and share-alike obligations may apply to derived databases.

The channel should prefer original visualizations and openly licensed datasets over downloaded creator footage. Verify the licence of every dependency, dataset, font, sound and asset at the time of use.
