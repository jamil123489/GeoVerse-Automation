# GeoVerse episode brief — Afghanistan's changing borders (60 seconds)

## Non-negotiable reference treatment
Reconstruct the visual grammar of the user's uploaded HyperFrames reference: a clean cream/off-white editorial canvas, restrained dark typography, thin map strokes, minimal callouts, progressive reveals, purposeful camera zoom/pan, short data comparisons and calm crossfades. The subject matter is Afghanistan's changing borders. Do not turn this into a slideshow or a generic stock-footage montage.

Add real satellite/terrain shots as short visual bridges: begin from a photorealistic oblique 3D satellite flyover, descend toward Afghanistan and the Hindu Kush, then transition into the same clean cartographic language for dated historical maps. The 3D terrain must be generated from a validated DEM with satellite texture draping; AI-generated terrain pictures are illustrative only and must never be presented as measured satellite data.

## Delivery
- Runtime: target 60 seconds, including opening hook.
- Master: 1920x1080, 16:9, 25 or 30 fps, H.264/AAC.
- Narration: Dari (Afghan Persian), one continuous, reviewed voice track.
- Subtitles and all on-screen map labels: English, synchronized to the approved narration.
- Visual identity: cream/off-white background, dark text, thin grey map outlines; restrained accent colours only to distinguish historical influence, negotiated frontier lines and current international boundaries.
- No flags, political emblems, slogans or decorative political symbolism.
- Human review required before publication.

## 60-second storyboard and voiceover draft

| Time | Picture/edit | Dari narration | English subtitle |
|---|---|---|---|
| 00:00–00:05 | Immediate hook: 3D satellite flyover across Hindu Kush; fast but smooth push-in; title appears after the first beat. | «مرزهای افغانستان همیشه همین‌گونه نبوده‌اند؛ در نزدیک به سه قرن، چگونه به شکل امروزی رسیدند؟» | Afghanistan's borders were not always what they are today. How did they take shape? |
| 00:05–00:13 | Camera pulls back from terrain to a clean regional map; Kandahar is pinpointed; 1747 appears. | «در ۱۷۴۷، احمدشاه درانی در قندهار دولت درانی را بنیان گذاشت؛ قلمرویی که از مرزهای امروز بسیار فراتر می‌رفت.» | In 1747, Ahmad Shah Durrani founded the Durrani state at Kandahar, whose reach extended far beyond today's borders. |
| 00:13–00:21 | Historical extent reveals progressively; use a soft fill and thin outline; label it clearly as approximate. | «این گستره، یک امپراتوری با حوزه‌های نفوذ گوناگون بود؛ نه مرزهای ثابت یک کشور امروزی.» | This was an empire of varying spheres of influence, not a modern state with fixed borders. |
| 00:21–00:31 | Smooth transition through dated maps; focus shifts to the north and west; a simple timeline marks 1870s–1880s. | «در قرن نوزدهم، رقابت قدرت‌ها و کمیسیون‌های مرزی، خطوط شمالی و غربی را به‌تدریج مشخص کرد.» | In the 19th century, imperial rivalry and boundary commissions gradually defined the northern and western frontiers. |
| 00:31–00:41 | Thin highlighted line appears in the east/south; then camera glides north toward Wakhan/Pamir; dates 1893 and 1895. | «توافق دیورند در ۱۸۹۳ و تعیین مرز پامیر در ۱۸۹۵، دو مرحله مهم این روند بودند.» | The 1893 Durand Agreement and the 1895 Pamir delimitation were two major milestones. |
| 00:41–00:52 | Satellite terrain flyover returns; current outline draws over terrain, then transitions to a flat modern political map with six neighbours. | «در دهه‌های بعد، به‌ویژه با توافق‌های مرزی غربی، شکل امروزی افغانستان تثبیت‌تر شد.» | Later agreements, especially along the western frontier, helped consolidate the modern outline of Afghanistan. |
| 00:52–01:00 | Clean final map; labels for six neighbouring states; short concluding title. | «از قندهار احمدشاه تا نقشه امروز؛ مرزها، داستان تاریخ، جغرافیا و دیپلماسی‌اند.» | From Ahmad Shah's Kandahar to today's map: borders tell a story of history, geography and diplomacy. |

## Historical cartography rules
- The 1747–1772 Durrani extent must be sourced and explicitly marked “Approximate historical reach” or “Schematic reconstruction.” It is not a cadastral boundary and must not be shown as the present-day Afghan outline.
- Separate imperial reach, political influence, treaty lines, surveyed/delimited frontiers and present-day international boundaries with distinct line styles and legends.
- Do not imply the entire modern border was finalized in 1893. Treat the northern, eastern/Pamir and western sectors as separate historical processes.
- The Durand Line is politically sensitive and contested in its legacy. Present the date and historical context neutrally; do not make a political claim about present-day status.
- The 1895 Pamir arrangement is not a substitute for the full northern frontier history.
- Any boundary geometry must come from a cited historical map or authoritative historical dataset. Do not use hand-drawn illustrative coordinates as factual lines.

## Production implementation
1. Create a 60-second episode timeline with a 5-second hook, not a shortened export of the existing long narration.
2. Build the terrain flyover from validated Copernicus DEM or another documented elevation source and a properly licensed satellite texture. Save source, date, CRS, resolution and licence.
3. Build the historical map shots in the reference's editorial style: cream canvas, minimal lines, progressive polygon reveal, animated camera framing, timeline/date chips, restrained labels and crossfades.
4. Use original map artwork for historical stages, with source references and uncertainty disclosed on-screen where needed.
5. Record/generate the Dari narration as one approved audio track; time English SRT against the actual audio, not estimated equal-duration captions.
6. Mix narration clearly above licensed music; export H.264/AAC.
7. Run ffprobe/black-frame/audio/subtitle checks and manually review every map, transition, claim, pronunciation and caption.
8. Deliver MP4, English SRT, Dari script, source/asset credits and QA report. Do not publish publicly without owner approval.

## Current implementation caveat
The repository contains a historical map animation builder and a separate DEM/satellite terrain still-image builder. Those are not yet a single integrated 60-second cinematic 3D flyover editor. Do not report the final episode as rendered until the terrain camera animation, historical map scenes, Dari narration, English captions and QA have actually been assembled and checked.
