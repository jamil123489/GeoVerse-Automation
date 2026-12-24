# GeoVerse High-Accuracy Documentary Pipeline

## Editorial defaults

- Channel: GeoVerse.
- Narration: Dari (Afghan Persian), unless an episode explicitly overrides it.
- Subtitles, titles, descriptions, map labels and thumbnail text: English.
- Main format: 16:9, 1920x1080, 25 fps, H.264 video, AAC audio.
- Shorts are derived from an approved long-form master; they do not replace it.
- Default production stack is open-source and local-first. No paid API may be enabled without the owner's explicit approval.
- No flags, political emblems, slogans or decorative political symbolism.

## Pipeline

1. **Brief** — define one central question, audience, geographic/time scope, intended duration and visual proof.
2. **Research ledger** — record every factual claim with a primary or authoritative source, exact URL, publication/data date, access date, relevant page/section, licence and confidence. Prefer NASA, USGS, ESA/Copernicus, authoritative government datasets, peer-reviewed research and official archives as appropriate.
3. **Claim review** — separate measured facts, estimates, interpretations and illustrative reconstructions. Never turn a schematic boundary, illustrative coordinate or generated image into a factual claim. Conflicting sources remain visible in the ledger.
4. **Script** — write natural Dari narration. Keep English on-screen labels short and consistent. Each factual paragraph must map to claim IDs in the source ledger.
5. **Shot plan** — every shot has a unique ID, duration, narration segment, visual purpose, camera move, data/source reference, attribution and status. At least 70% of runtime should contain meaningful motion: animated maps, moving satellite/archival footage, 3D terrain camera moves or data animation.
6. **Geospatial assets** — prefer reproducible QGIS/GeoPandas/Blender workflows and authoritative source data. Record CRS, resolution, acquisition date, scale, projection, boundaries and licence. Use correct historical boundaries for the period shown.
7. **Narration** — generate a local Piper draft where the selected Dari voice is suitable; listen to the complete file and manually correct names, stress, pauses and pronunciation. If the voice quality is poor, use a human recording rather than publishing poor TTS.
8. **Subtitles** — create English translation from the approved Dari script, align to the final audio (Whisper/whisper.cpp or reviewed manual timing), export SRT, and inspect timing and line breaks. Never invent timings by evenly splitting text.
9. **Edit and render** — assemble maps, footage, narration, captions, sound and source credits. Keep project files and asset manifest with the episode.
10. **QA gates** — run technical ffprobe validation; review factual claims, cartography, image rights, narration, English subtitle accuracy, safe margins, title/thumbnail promise and visual continuity. A human owner must approve the final master.
11. **Delivery** — MP4 master, English SRT, thumbnail, title/description/tags, chapters, source ledger, asset/licence manifest and QA report. Public YouTube publishing is never automatic; private test upload only after explicit request.

## Technical acceptance

- 1920x1080 minimum, 25 fps target, H.264 video and AAC audio.
- Video and audio streams must both exist; duration must be at least 60 seconds for a documentary export.
- No empty, corrupt or zero-byte media files.
- Audio should be intelligible, without clipping or accidental silence; loudness target is approximately -16 LUFS integrated for stereo web video and true peak no higher than -1.5 dBTP.
- Captions must be human-reviewed for translation, spelling, synchronization and safe-area placement.
- Every map must show appropriate scale/context and must not imply unsupported positional precision.
- Every factual number, boundary and date must be traceable to a source.
- Every visual asset must have a recorded origin and compatible usage rights.

## Local setup

Install Python 3.11+, FFmpeg/ffprobe, Git, QGIS (when making GIS assets), Blender (for 3D terrain) and the project Python requirements. The existing repository contains the AI Video Factory Studio/CLI, Afghanistan GIS assets, MapCast/OpenAnimateMyMaps/MapStage integrations and a local Persian TTS workflow.

Run the existing Afghanistan history build from the repository root:

```bash
python -m pip install -r video-style-learning/requirements.txt
python video-style-learning/build_afghanistan_history.py
python scripts/validate_video.py --video output/afghanistan-history/GeoVerse-Afghanistan-Borders-History.mp4
```

The current Afghanistan history builder creates a specific historical-boundaries episode. It is not yet a universal topic-to-documentary engine, and its generated narration is Persian TTS that requires listening and editorial review. The high-accuracy pipeline above is the acceptance standard for expanding it to other subjects.

## Cost and security

- Prefer local/open-source rendering and TTS.
- Do not commit API keys, OAuth tokens, private source footage or model credentials.
- Do not use paid image/video/voice services without explicit approval.
- Verify licences for datasets, map tiles, fonts, soundtracks, archival media and model weights.
- Keep YouTube uploads private by default; public release requires separate owner approval.
