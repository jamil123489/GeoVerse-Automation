#!/usr/bin/env python3
"""Build a transparent GeoVerse audience report from YouTube Studio CSV exports."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

REQUIRED = {"title", "format", "topic_pillar", "views"}
WEIGHTS = {"ctr": 0.25, "avg_percentage_viewed": 0.30, "subscribers_per_1k": 0.20, "engagement_per_1k": 0.10, "views": 0.15}

def number(row, key):
    raw = (row.get(key) or "").strip().replace(",", "")
    if not raw:
        return None
    if key == "ctr" and raw.endswith("%"):
        raw = raw[:-1]
    try:
        value = float(raw)
        if key in {"ctr", "avg_percentage_viewed"} and value > 1:
            value /= 100.0
        return value
    except ValueError:
        return None

def percentile(values, value):
    if len(values) <= 1:
        return 0.5
    ordered = sorted(values)
    below = sum(v < value for v in ordered)
    equal = sum(v == value for v in ordered)
    return (below + (equal - 1) / 2) / (len(ordered) - 1)

def load_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError("CSV missing required columns: " + ", ".join(sorted(missing)))
        rows = []
        for raw in reader:
            views = number(raw, "views")
            if not raw.get("title", "").strip() or views is None:
                continue
            row = dict(raw)
            row["_views"] = max(0, views)
            row["_ctr"] = number(raw, "ctr")
            row["_retention"] = number(raw, "avg_percentage_viewed")
            likes = number(raw, "likes") or 0
            comments = number(raw, "comments") or 0
            subs = number(raw, "subscribers_gained") or 0
            row["_subs_per_1k"] = 1000 * subs / max(views, 1)
            row["_engagement_per_1k"] = 1000 * (likes + comments) / max(views, 1)
            rows.append(row)
        return rows

def build_report(rows):
    if not rows:
        return """# GeoVerse audience insights

**Status: no channel-performance data imported.**

No audience preference is inferred. The analytics CSV currently contains only its header or no usable video rows.

## Next step
Export video-level analytics from YouTube Studio for a consistent recent period (ideally the last 90 days), add the rows to data/youtube-analytics.csv, and rerun the GitHub Actions workflow.

Include impressions, CTR, average view duration, average percentage viewed, views, likes, comments and subscribers gained where available. Keep Shorts and long-form labelled separately.

Until then, use data/topic-backlog.csv only as a hypothesis list, not as evidence of what viewers prefer.
"""
    metric_map = {"ctr": "_ctr", "avg_percentage_viewed": "_retention", "subscribers_per_1k": "_subs_per_1k", "engagement_per_1k": "_engagement_per_1k", "views": "_views"}
    available = {m: [r[field] for r in rows if r[field] is not None] for m, field in metric_map.items()}
    available = {m: vals for m, vals in available.items() if vals}
    active_weights = {k: v for k, v in WEIGHTS.items() if k in available}
    weight_total = sum(active_weights.values())
    scored = []
    for row in rows:
        score = 0.0
        for metric, weight in active_weights.items():
            value = row[metric_map[metric]]
            if value is not None:
                score += (weight / weight_total) * percentile(available[metric], value)
        row["_score"] = score
        scored.append(row)
    scored.sort(key=lambda r: r["_score"], reverse=True)
    pillars, formats = defaultdict(list), defaultdict(list)
    for r in scored:
        pillars[r.get("topic_pillar") or "unspecified"].append(r)
        formats[r.get("format") or "unspecified"].append(r)
    lines = ["# GeoVerse audience insights", "", f"**Videos analysed:** {len(rows)}  ", "**Method:** within-this-export percentile score; not a prediction of future views.", "", "## Strongest videos in this dataset", "", "| Rank | Video | Format | Pillar | Views | CTR | Avg viewed | Subs/1k views |", "|---:|---|---|---|---:|---:|---:|---:|"]
    for i, r in enumerate(scored[:10], 1):
        ctr = "—" if r["_ctr"] is None else f'{r["_ctr"]*100:.1f}%'
        ret = "—" if r["_retention"] is None else f'{r["_retention"]*100:.1f}%'
        lines.append(f'| {i} | {r["title"].replace("|", "/")} | {r.get("format","")} | {r.get("topic_pillar","")} | {int(r["_views"])} | {ctr} | {ret} | {r["_subs_per_1k"]:.2f} |')
    lines += ["", "## Pillar and format signals", ""]
    for label, groups in (("Topic pillars", pillars), ("Formats", formats)):
        lines += [f"### {label}", "", "| Group | Videos | Median views | Median retention |", "|---|---:|---:|---:|"]
        for name, items in sorted(groups.items(), key=lambda x: len(x[1]), reverse=True):
            vs = sorted(x["_views"] for x in items)
            rs = sorted(x["_retention"] for x in items if x["_retention"] is not None)
            lines.append(f"| {name} | {len(items)} | {int(vs[len(vs)//2])} | {'—' if not rs else f'{rs[len(rs)//2]*100:.1f}%'} |")
        lines.append("")
    lines += ["## Editorial decisions", "", "- Make the next batch from the strongest-performing pillar only when it has at least 3 videos; otherwise treat the signal as preliminary.", "- Compare Shorts with Shorts and long-form with long-form. Do not rank unlike formats by raw views.", "- High CTR with weak retention may indicate a title/thumbnail promise mismatch. Strong retention with weak CTR may indicate packaging needs work.", "- Subscriber conversion and engagement are supporting signals; inspect individual videos before changing strategy.", "- Small samples are noisy. Recheck after another 4–6 uploads.", "", "## Data limitations", "", "This report only analyses rows supplied in the CSV. It does not access private channel analytics automatically, infer viewer demographics, or guarantee future performance.", ""]
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--analytics", default="data/youtube-analytics.csv")
    parser.add_argument("--out", default="reports/audience-insights.md")
    args = parser.parse_args()
    source, target = Path(args.analytics), Path(args.out)
    rows = load_rows(source) if source.exists() else []
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(build_report(rows), encoding="utf-8")
    print(f"Analysed {len(rows)} video rows. Report: {target}")

if __name__ == "__main__":
    main()
