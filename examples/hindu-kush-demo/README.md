# GeoVerse Hindu Kush demo episode

This folder documents the first rendered sample delivered with the GeoVerse project.

## Render profile
- Output: MP4, H.264 video, AAC audio
- Frame: 1920x1080, 16:9
- Frame rate: 24 fps
- Duration: approximately 20.6 seconds
- Narration: offline eSpeak Persian voice (synthetic; not a natural Dari voice actor)
- Subtitles: English, burned into the video

## Scientific and editorial disclosure
The 3D mountain surface in this demo is procedural and illustrative. It is **not** derived from a measured DEM, and it must not be presented as a geospatially accurate model of the Hindu Kush. The video itself labels the terrain as illustrative. The narration is a synthetic Persian-language approximation and should be replaced with a reviewed Dari voice recording before a polished channel release.

## Next production step
Replace the procedural surface with a verified Afghanistan/Hindu Kush DEM, preserve CRS and vertical datum metadata, generate contours from that DEM, and rerender using `terrain-engine`. Add dataset citation and license details to the episode manifest before publication.
