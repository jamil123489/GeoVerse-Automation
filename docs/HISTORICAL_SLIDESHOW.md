# Historical Slideshow Video Generator

This is a lightweight, free, FFmpeg-based renderer for image-led GeoVerse documentaries. It complements the existing Remotion/Studio pipeline; it does not replace it.

## What it does

- Reads an ordered JSON manifest of still images and per-slide durations.
- Applies a slow Ken Burns push-in to each image.
- Joins shots with 0.65-second crossfades.
- Adds a Dari narration track when supplied.
- Burns English SRT subtitles into the picture by default (or leaves the SRT separate).
- Exports MP4/H.264, 1920×1080, 25 fps, AAC audio.

No Python packages or paid media APIs are required. Install Python 3.10+ and FFmpeg (including FFprobe). Burned-in subtitles require FFmpeg's `subtitles`/libass filter.

## Run locally

From the repository root:

```bash
python video/slideshow.py \
  --manifest video/examples/afghanistan-part-04.json \
  --output output/afghanistan-part-04.mp4
```

The example manifest is a template. Put the six referenced image files, Dari voiceover MP3 and English SRT under `video/examples/media/` before running it. The renderer resolves media paths relative to the manifest, not the current working directory.

To keep subtitles as a separate SRT rather than burn them in:

```bash
python video/slideshow.py --manifest path/to/episode.json \
  --output output/episode.mp4 --no-burn-subtitles
```

## Manifest format

```json
{
  "title": "Episode title",
  "voiceover": "media/narration.mp3",
  "subtitles": "media/captions-en.srt",
  "slides": [
    { "image": "media/01.jpg", "duration": 6 },
    { "image": "media/02.jpg", "duration": 7.5 }
  ]
}
```

- `slides` is required and must contain at least one image.
- `duration` is seconds per slide and must be greater than 0.65 seconds.
- `voiceover` and `subtitles` are optional; omit them for a silent visual draft.
- The narration is not stretched. Make the slide timeline long enough for the narration; the renderer checks that the final file is not unexpectedly short.

## GitHub Actions

Open **Actions → GeoVerse Historical Slideshow → Run workflow**, enter the manifest path and output filename, and run it. The workflow installs FFmpeg, renders the MP4 and uploads it as a downloadable workflow artifact. It does not publish to YouTube automatically.

## Editorial and historical safeguards

Use source-verified archival images and maps. Historical influence areas must be labelled approximate; do not draw modern international borders onto earlier empires as if they were identical. Avoid flags, political slogans and invented map labels. Keep the episode's narration and subtitle timing aligned, and review the finished MP4 before publishing.
