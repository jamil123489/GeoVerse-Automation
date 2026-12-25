#!/usr/bin/env python3
"""Generate a YouTube title/description/tags package from an episode JSON."""
import argparse, json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("--out", type=Path, default=Path("output/youtube"))
    a = p.parse_args()
    data = json.loads(a.project.read_text(encoding="utf-8"))
    ep = data.get("episode", {})
    title = str(ep.get("title_en", "")).strip()
    if not title:
        raise SystemExit("episode.title_en is required")
    scenes = data.get("scenes", [])
    narration = "\n\n".join(str(s.get("narration_fa", "")).strip() for s in scenes if s.get("narration_fa"))
    description = str(ep.get("description_en", "")).strip()
    sources = []
    for scene in scenes:
        for source in scene.get("sources", []):
            if isinstance(source, str):
                sources.append(source)
            elif isinstance(source, dict) and source.get("url"):
                sources.append(str(source["url"]))
    lines = [description, "", "Narration: Dari | Subtitles: English", "", "Sources and data:"]
    lines += [f"- {url}" for url in dict.fromkeys(sources)] or ["- Add and verify source URLs before publication."]
    lines += ["", "GeoVerse — geography, maps and terrain visualizations.", "", "Editorial note: Verify all geographic claims, source licenses and data dates before publishing."]
    payload = {"title": title[:100], "description": "\n".join(lines), "tags": ["GeoVerse", "geography", "Afghanistan", "GIS", "maps", "terrain", "documentary"], "language": "en", "narration_language": "fa-AF", "subtitle_file": "subtitles-en.srt", "publication_status": "DRAFT — human review required"}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "youtube-metadata.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (a.out / "youtube-description.txt").write_text(payload["description"], encoding="utf-8")
    print(f"YouTube metadata written to {a.out}")


if __name__ == "__main__":
    main()
