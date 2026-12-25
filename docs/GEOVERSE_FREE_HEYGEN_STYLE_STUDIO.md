# GeoVerse Studio — Free HeyGen-style workflow

This is the implementation plan for a free, open-source, copy/paste video studio for GeoVerse. It recreates the *workflow pattern* of HeyGen (script → scenes → voice → presenter/character → video → subtitles → export), not HeyGen's proprietary code, models, avatars, or hosted service.

## Important runtime boundary

GitHub stores the source code, templates, workflows and documentation. GitHub Pages can host a static control panel, but GitHub itself does not provide a free GPU for AI video inference. A truly no-subscription workflow therefore runs inference on the creator's own computer using local open-source models. GitHub Actions is reserved for lightweight checks and packaging, not long GPU renders.

## Target user experience

1. Open the GeoVerse Studio dashboard.
2. Paste a script or topic.
3. Choose format: YouTube 16:9 or Shorts 9:16.
4. Choose presenter mode:
   - Map documentary (no avatar; preferred for geography accuracy).
   - Presenter/character clip (only where a suitable locally installed model/workflow exists).
5. Choose narration language and voice; default GeoVerse profile: Dari narration, English subtitles and English map labels.
6. Split script into scenes and edit each scene's visual prompt.
7. Generate scene stills/clips locally.
8. Add narration, subtitles, music/SFX, map graphics and transitions.
9. Preview and approve.
10. Export MP4, SRT, thumbnail and YouTube metadata.

## Recommended free stack

| Layer | Tool | Responsibility |
|---|---|---|
| Source control | GitHub | Code, prompt templates, reusable presets and version history |
| Web interface | Existing AI Video Factory Studio / lightweight local dashboard | Copy/paste script, scene editor, settings and approvals |
| Video inference | ComfyUI with a compatible local video model (e.g. Wan or LTX family) | Image-to-video and text-to-video clips |
| Character/presenter workflows | Castcut or compatible ComfyUI workflows | Consistent characters and talking clips; optional |
| Accurate geography | QGIS + Natural Earth / other licensed GIS data | Correct boundaries, terrain, labels and map animation |
| 3D terrain | Blender | Terrain and camera animation |
| Voice | Local TTS such as Kokoro or another compatible local voice model | Narration; Dari voice quality must be tested before adoption |
| Captions | faster-whisper or Whisper | Speech transcription and SRT timing |
| Editing/export | FFmpeg / Remotion | Scene assembly, captions, audio mix and MP4 export |

Upstream references:
- ComfyUI: https://github.com/comfyanonymous/ComfyUI
- Castcut: https://github.com/doodersrage/castcut
- OpenVideo Studio: https://github.com/melayyoub/openvideo-studio
- AI Video Studio pipeline: https://github.com/06pratyush/ai-video-pipeline
- QGIS: https://github.com/qgis/QGIS
- Blender: https://github.com/blender/blender
- FFmpeg: https://github.com/FFmpeg/FFmpeg

Check each project's current model and dependency licences before use. Open-source code does not automatically make every model weight, voice, font, music track or generated asset unrestricted.

## Hardware and cost

- Software and workflow code: free/open-source.
- Local inference: no per-video API charge, but requires compatible hardware, storage, electricity and model downloads.
- Practical AI video generation commonly needs a capable GPU; requirements vary significantly by model, quantization and resolution. Do not promise that CPU-only or a free GitHub runner can render AI video.
- No paid Fal, HeyGen, Runway, Replicate or other hosted API is called by default.
- If local GPU is unavailable, the free fallback is a map/motion-graphics pipeline using QGIS, Blender, Manim and FFmpeg; this is not the same as photorealistic generative video.

## GeoVerse defaults

- Narration: Dari.
- Subtitles, titles, descriptions, map labels and thumbnail text: English.
- Topics: Afghanistan geography, GIS, remote sensing, physical geography and map-based explainers.
- Visual accuracy: geographic boundaries and map labels must come from verified GIS data, never be hallucinated by a video model.
- No political flags, slogans or political symbols in generated visuals.
- Human approval is required before public YouTube upload.

## Implementation phases

### Phase 1 — Reliable free MVP
- Keep the existing repository and Studio; do not replace the upstream project wholesale.
- Add a GeoVerse preset, scene prompt templates, export settings and a zero-paid-provider profile.
- Use QGIS/Blender/Manim assets for geography and FFmpeg/Remotion for final assembly.
- Add a single local launch/setup guide and a sample episode template.

### Phase 2 — Local AI clips and voice
- Connect ComfyUI through its local API.
- Add model/workflow selection only for models actually installed and tested.
- Add local TTS and speech-to-text adapters.
- Cache generated assets and resume failed jobs.

### Phase 3 — Presenter mode
- Add optional character consistency and lip-sync workflows after the local model stack is tested.
- Keep presenter mode optional; geography scenes remain map-first.
- Never claim a digital presenter or voice is available until the required model is installed and verified.

### Phase 4 — GitHub automation
- GitHub Actions runs lint, tests and packaging.
- Optional static dashboard deployment to GitHub Pages.
- Never place API keys, OAuth tokens or private credentials in source files.
- YouTube upload remains private/unlisted until the owner explicitly approves public release.

## Acceptance checklist

- [ ] User can paste a script and edit scene prompts.
- [ ] 16:9 and 9:16 project presets work.
- [ ] Dari narration and English SRT can be exported.
- [ ] Geography layers are sourced and labels are checked.
- [ ] Render can resume after interruption.
- [ ] No paid API is called by default.
- [ ] Final MP4 plays and passes ffprobe checks.
- [ ] Thumbnail and YouTube metadata are exported.
- [ ] Public YouTube publishing requires explicit human approval.
