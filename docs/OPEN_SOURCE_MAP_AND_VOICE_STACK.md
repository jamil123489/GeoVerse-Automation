# GeoVerse Open-Source Map Animation and Persian Voice Stack

## Map animation
- **QGIS Animation Workbench**: https://github.com/timlinux/QGISAnimationWorkbench — QGIS 3.x animation plugin for globe spins, fly-throughs and animated map scenes.
- **QuickMapCine**: https://pixelleddimensions.com/projects/quickmapcine — QGIS 3D camera paths and terrain fly-through export; requires QGIS 3.36+ and FFmpeg.
- **MapReel**: https://github.com/hdus/map-reel — QGIS zoom, route animation and 3D terrain flight workflow.
- **MapCast**: https://github.com/21prnv/mapcast — open-source animated map videos, globe dive and camera flights. Use custom, source-verified historical geometries for past borders; default modern country outlines are not historical evidence.
- **Blender**: use for 3D terrain, camera choreography and compositing when QGIS output needs cinematic enhancement.
- **FFmpeg**: final audio/video assembly, subtitles and H.264 encoding.

Recommended approach for this documentary: QGIS + DEM terrain for accurate geographic context; MapReel/QuickMapCine for camera movement; Blender for selected hero shots; FFmpeg for final assembly. Evaluate MapCast as an additional renderer, not as the source of historical border truth.

## Persian narration
Preferred first local test: **Mana Persian Piper** model:
https://huggingface.co/MahtaFetrat/Mana-Persian-Piper

Install:
```bash
pip install piper-tts
git clone https://huggingface.co/MahtaFetrat/Mana-Persian-Piper assets/voices/mana-persian-piper
```

Generate narration after downloading the model:
```bash
python scripts/generate_persian_narration.py \
  --input content/longform/afghanistan-borders/voiceover-fa.md \
  --model assets/voices/mana-persian-piper/fa_IR-mana-medium.onnx \
  --output output/afghanistan-narration.wav
```

Piper is an offline neural TTS engine. It does **not** make a real human recording. The Mana model is trained on Persian speech data and is a reasonable free starting point for a natural documentary voice. Listen to a short sample first; compare with the available Persian voices (Amir, Ganji, Gyro, Reza Ibrahim) if pronunciation or prosody is unsatisfactory. A genuinely human voice requires a human recording or a separately licensed voice recording.

## Rights and attribution
- Confirm the exact model and dataset license before commercial publication.
- Keep model binaries, reference videos and generated media out of Git unless there is a clear license and a reason to distribute them.
- Keep source URLs and attribution in the video description and end credits.
- Never download or reuse a random person's voice recording without permission.
