# GeoVerse Style-Learning Video Generator

## Product goal
The owner supplies a reference video and a new topic. The system analyzes the reference, saves a reusable visual/style profile, then creates a new, original video that follows the learned production pattern.

This is **style extraction and template conditioning**, not model training from one video. A single reference can teach measurable editing and visual conventions; several reference videos are better for learning a stable channel style. The generator must not reproduce the reference footage, script, music, watermark, or copyrighted assets.

## User workflow
1. Upload/select a reference video in the private GeoVerse Studio.
2. Analyze it and preview an editable Style Profile.
3. Save the approved profile as a named preset (for example, GeoVerse Documentary v1).
4. Enter a new topic and choose Shorts or long-form.
5. Generate research notes, script, storyboard, maps/visuals, narration, captions, and edit instructions.
6. Render a new video using the saved profile.
7. Review factual accuracy, rights, captions, audio, and export.
8. Owner approves; only then may the existing private-upload workflow be used. Public publishing always requires a separate explicit approval.

## What to extract from a reference
- Technical: duration, aspect ratio, resolution, frame rate, audio loudness.
- Structure: scene boundaries, shot durations, intro/hook, transitions, ending and CTA.
- Visual language: dominant palette, contrast, typography (where detectable), title placement, map/image balance, motion and zoom patterns.
- Audio: speech/music balance, speech pace, pauses and sound-effect density.
- Captions: position, line length, timing, capitalization and emphasis.
- Editing rhythm: average and distribution of shot lengths, cuts per minute, pacing curve.

Store estimates with confidence scores. OCR/font identification and semantic interpretation are suggestions that require review, not guaranteed facts.

## Suggested open-source implementation
- Python 3.11+ orchestration and FastAPI backend.
- FFmpeg/ffprobe for media probing, frame extraction, audio processing and final encoding.
- PySceneDetect + OpenCV for shot boundaries and visual measurements.
- Whisper/faster-whisper for local speech transcription and timestamps (model download required).
- OCR (Tesseract) for on-screen text; optional.
- librosa for audio features; optional.
- Jinja2/YAML or JSON for editable style profiles.
- MoviePy or FFmpeg filter graphs for assembly. For map-led content, generate original map animations with QGIS/Python or a web-map renderer.
- Optional local vision-language model for scene descriptions. Keep the system usable without paid APIs.

## Style profile schema (initial)
```json
{
  "profile_name": "GeoVerse Documentary v1",
  "source_video": "private local asset reference",
  "format": {"aspect_ratio": "9:16", "target_fps": 30},
  "pacing": {"target_duration_seconds": 30, "shot_seconds_median": 3.0},
  "structure": ["hook", "context", "main_visual_sequence", "takeaway", "cta"],
  "visuals": {"map_to_footage_ratio": 0.7, "motion": ["slow_zoom", "pan"], "palette": []},
  "titles": {"position": "lower_third", "font_family": "review_required"},
  "captions": {"position": "bottom_safe_area", "max_lines": 2},
  "audio": {"narration_first": true, "music_ducking": true},
  "confidence": {},
  "human_review_required": true
}
```

All example values are defaults/placeholders until measured from the user's reference. Never present them as learned results.

## Repository layout target
- studio/ — private local web interface and upload handling
- analyzer/ — probe, scene, OCR, audio and caption analysis
- profiles/ — approved JSON/YAML style presets (no source video)
- generator/ — topic-to-storyboard and render orchestration
- templates/ — reusable intro, map, title, caption and outro layouts
- scripts/ — CLI commands for analyze, profile review, generate and render
- tests/ — unit tests and a short synthetic sample fixture
- docs/ — setup, privacy, licensing and operator guide

## Minimum viable milestones
1. **Analyzer MVP:** accept a local MP4, extract metadata, scene timestamps, thumbnails, transcript and basic audio statistics; output a draft JSON profile.
2. **Profile review:** show scene timeline and extracted settings; let the owner correct and save the profile.
3. **Template renderer:** generate a short sample from original/licensed assets using the saved profile.
4. **Topic workflow:** create a fact-checked script and storyboard for a new topic; map every factual claim to a source.
5. **Quality gate:** compare output pacing/layout against the profile; flag missing citations, clipping, subtitle overflow, audio peaks and aspect-ratio errors.
6. **Private publishing:** integrate only with the existing OAuth-based private upload workflow after owner review.

## Privacy, copyright and safety
- Keep uploaded reference videos outside the Git repository; do not commit large or private video files.
- Store only derived style settings and user-approved thumbnails in Git.
- Use local storage by default. Do not expose the Studio publicly; bind to localhost unless secure authentication and deployment are deliberately configured.
- Do not train on, copy, or redistribute third-party footage, voice, music, logos or distinctive protected assets without permission.
- A style profile should capture general production characteristics, not clone a creator's identity or voice.
- Research and verify geography/history claims and map boundaries independently for every new video.

## Acceptance test
Given one user-authorized reference MP4 and a new topic, the system produces:
- a draft style profile with measurable fields and confidence indicators;
- a scene-by-scene storyboard and original script;
- a rendered MP4 in the requested format using original or properly licensed assets;
- a QA report and editable project files;
- no upload or public release without the owner's explicit approval.

## Important implementation boundary
GitHub stores code, configuration and workflow history; it does not itself learn from a video or render a video merely because the file is in the repository. Analysis/rendering must run on the owner's computer or a separately configured runner with sufficient CPU/GPU, disk space and dependencies. GitHub Actions can automate lightweight jobs, tests and orchestration, but hosted runner limits and storage make it unsuitable as the default place to process large videos.
