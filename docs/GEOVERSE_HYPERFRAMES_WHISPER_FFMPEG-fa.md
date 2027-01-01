# GeoVerse local video engine: HyperFrames + FFmpeg + Whisper

This integration is additive. It does not replace the existing AI Video Factory/Remotion renderer or alter the upstream `heygen-com/hyperframes` repository.

## Roles

- **HyperFrames** (Apache-2.0): optional HTML/CSS/JavaScript composition and deterministic MP4 renderer. Use it for map-first scenes, typography, camera moves and reusable motion-graphics compositions.
- **FFmpeg / ffprobe**: local media processing, audio/video muxing, subtitle burn-in and technical validation. HyperFrames itself also requires FFmpeg for local rendering.
- **OpenAI Whisper** (MIT): local speech recognition. The GeoVerse helper creates a Dari transcript and, by default, a separate English translation SRT from the final Dari narration.

## Five-second smoke test

A starter motion composition is included at `examples/hyperframes-smoke/index.html`. It is a non-geospatial visual fixture for validating the renderer, frame size, timing, animation and MP4 export; it is not a geographically accurate map and must not be used as historical map data.

GitHub Actions runs `.github/workflows/hyperframes-smoke.yml` on relevant pull-request changes or manual dispatch. The workflow pins HyperFrames CLI `0.10.85`, installs FFmpeg and browser libraries, renders the five-second 1920×1080 sample, validates its duration and video stream with ffprobe, and stores the MP4 as a seven-day workflow artifact. It compiles the Whisper helper scripts but deliberately does not download large Whisper model weights in CI.

## Install on Windows (PowerShell)

Install Node.js 22.19+ (the current HyperFrames CLI requirement), Python 3.10+, and FFmpeg. Make sure `ffmpeg` and `ffprobe` are on PATH.

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-whisper.txt
npx hyperframes --help
pnpm media:doctor
```

The first Whisper run downloads the selected model weights. Choose `small` for a practical first test; larger models need more RAM/VRAM and run more slowly.

## Create subtitles from Dari narration

```powershell
python scripts/whisper_transcribe.py .\voiceover.wav --model small --language fa --output-dir .\out\subtitles
```

Outputs:
- `voiceover.dari.srt` — speech transcript in Persian/Dari script.
- `voiceover.en.srt` — Whisper's English translation.
- `voiceover.dari.txt` and `voiceover.en.txt` — plain-text versions.

Whisper's `fa` language option represents Persian and may not perfectly distinguish Afghan Dari vocabulary, names or pronunciation. Human review is mandatory, especially for Afghan place names, historical names, dates and boundary terminology. Translation is a draft, not a certified translation.

## HyperFrames workflow

Create a separate composition workspace rather than copying HyperFrames source into this repository:

```powershell
npx hyperframes init .\out\geoverse-hyperframes --skip-skills --non-interactive --resolution landscape
cd .\out\geoverse-hyperframes
npx hyperframes preview
npx hyperframes render --output ..\geoverse-preview.mp4
```

Use the official project skills and composition catalog for the current CLI workflow: https://github.com/heygen-com/hyperframes

The repository already has a HyperFrames motion export experiment at `scripts/export-hyperframes-motion.ts`. Treat that exporter as an experimental bridge until its scaffold and render output pass a real smoke test. Do not remove the existing renderer before a GeoVerse episode has rendered and passed review through the new path.

## FFmpeg examples

Mux a narration track with a rendered video:

```powershell
ffmpeg -i scene.mp4 -i narration.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```

Burn reviewed English subtitles into a copy:

```powershell
ffmpeg -i final.mp4 -vf "subtitles=voiceover.en.srt" -c:v libx264 -crf 18 -c:a copy final-subtitled.mp4
```

Validate the output:

```powershell
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of json final.mp4
```

## GeoVerse defaults and safeguards

- Dari narration; English subtitles and on-screen labels.
- Documentary master: 16:9, 1920x1080; Shorts: separately composed 9:16.
- Local/open-source tools first. No paid API is required by these three components.
- Keep source maps, licences, asset manifests and historical claims attached to each episode.
- No flags, political emblems, slogans or decorative political symbolism in GeoVerse visuals.
- Do not publish Whisper output without checking names, facts, timing and translation.
- Do not commit model weights, voice recordings, API keys or generated media to Git.
- FFmpeg builds can include LGPL- or GPL-licensed components. Check the exact build and comply with its licence; do not assume every binary has identical terms.

## Current migration strategy

The project remains backward-compatible: the existing AI Video Factory pipeline remains the stable default. HyperFrames is added as an optional renderer; FFmpeg remains the shared local media layer; Whisper becomes an optional local transcription/translation stage. After a successful 5-second geographic map-animation test and a 60–90-second documentary acceptance test, the HyperFrames path can be promoted to the default renderer in a separate reviewed change.
