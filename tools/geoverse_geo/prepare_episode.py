#!/usr/bin/env python3
"""Create a reproducible GeoVerse geography production kit (stdlib only)."""
from __future__ import annotations
import argparse, csv, json, re
from datetime import datetime, timezone
from pathlib import Path

def slugify(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return value[:64] or "geography-episode"

def write_csv(path: Path, headers: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--format", choices=("both", "short", "long"), default="both")
    parser.add_argument("--output", default="production")
    args = parser.parse_args()
    root = Path(args.output) / slugify(args.topic)
    root.mkdir(parents=True, exist_ok=True)
    formats = ["short", "long"] if args.format == "both" else [args.format]
    manifest = {
        "brand": "GeoVerse",
        "topic": args.topic,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "formats": formats,
        "language": {"narration": "Dari (Afghan Persian)", "subtitles": "English", "map_labels": "English"},
        "visual_rules": ["accurate geography", "source-attributed maps", "no political flags or slogans"],
        "status": "brief-created",
        "approval_required_before_publication": True,
    }
    (root / "episode.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    (root / "research-ledger.csv").write_text(
        "claim_id,claim,source_title,source_url,publisher,publication_or_data_date,accessed_utc,licence,confidence,review_status\n",
        encoding="utf-8")
    (root / "asset-ledger.csv").write_text(
        "asset_id,filename,origin_url,creator,licence,attribution_required,attribution_text,usage_notes,review_status\n",
        encoding="utf-8")
    (root / "shotlist.csv").write_text(
        "shot_id,format,duration_seconds,narration_dari,visual_description,geographic_extent,camera_move,source_claim_ids,asset_ids,on_screen_label,attribution,review_status\n",
        encoding="utf-8")
    (root / "narration-fa.md").write_text(
        f"# سناریوی دری: {args.topic}\n\n"
        "## پرسش مرکزی\n[پرسش مشخصی که ویدیو پاسخ می‌دهد]\n\n"
        "## متن گویندگی\n[متن راوی را اینجا بنویسید؛ هر ادعای factual باید شناسه‌ای در research-ledger داشته باشد.]\n",
        encoding="utf-8")
    (root / "subtitles-en.md").write_text(
        f"# English subtitle translation: {args.topic}\n\n"
        "[Translate the approved Dari narration. Final SRT timing must be aligned to the recorded audio, not estimated evenly.]\n",
        encoding="utf-8")
    (root / "README.md").write_text(f"""# GeoVerse production kit — {args.topic}

This is a research and editorial package, not a finished video.

## Formats
{chr(10).join(f"- {name}: {'9:16, 25–45 seconds, one idea and an immediate visual hook' if name == 'short' else '16:9, 6–10 minutes, question-led visual explanation'}" for name in formats)}

## Required workflow
1. Add each verifiable geographic claim to `research-ledger.csv`; prioritize official datasets, scientific publications and primary sources.
2. Record every downloaded image, map, sound and font in `asset-ledger.csv`; check licence and attribution before use.
3. Write the Dari narration and English translation. Keep titles, map labels and subtitles in English.
4. Plan shots in `shotlist.csv`. Every factual visual must point to claim IDs and asset IDs.
5. Build maps from reproducible data with QGIS/GeoPandas; use Blender for 3D terrain and camera animation; use Manim for explanatory diagrams.
6. Assemble and encode with the repository's rendering pipeline and FFmpeg.
7. Review geographic accuracy, map projection, captions, sound, asset rights and final playback.
8. Obtain owner approval before any public upload.

## Quality rules
- Never invent boundaries, coordinates, measurements or statistics.
- Distinguish current geography from historical geography and label the date/period.
- Do not use generated imagery as evidence for a factual geographic claim.
- No political flags, emblems or slogans.
- Human review is mandatory; automated checks do not certify factual accuracy.
""", encoding="utf-8")
    print(f"Created production kit: {root}")

if __name__ == "__main__":
    main()
