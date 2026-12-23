#!/usr/bin/env python3
"""Fetch genuine channel performance from the official YouTube Analytics API."""
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "youtube-analytics.csv"
LABELS = ROOT / "data" / "video-labels.csv"
FIELDS = [
    "video_id", "title", "format", "topic_pillar", "published_at", "views",
    "impressions", "ctr", "avg_view_duration_seconds", "avg_percentage_viewed",
    "likes", "comments", "subscribers_gained", "estimated_minutes_watched", "shares"
]

def request_json(url, headers=None, data=None):
    req = urllib.request.Request(url, headers=headers or {}, data=data)
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))

def get_access_token():
    required = ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing GitHub Actions secrets: " + ", ".join(missing))
    payload = urllib.parse.urlencode({
        "client_id": os.environ["GOOGLE_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    result = request_json(
        "https://oauth2.googleapis.com/token",
        {"Content-Type": "application/x-www-form-urlencoded"},
        payload,
    )
    if "access_token" not in result:
        raise RuntimeError("Google OAuth did not return an access token.")
    return result["access_token"]

def load_labels():
    labels = {}
    if LABELS.exists():
        with LABELS.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                vid = (row.get("video_id") or "").strip()
                if vid:
                    labels[vid] = {
                        "format": (row.get("format") or "unclassified").strip(),
                        "topic_pillar": (row.get("topic_pillar") or "unclassified").strip(),
                    }
    return labels

def main():
    token = get_access_token()
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=int(os.getenv("ANALYTICS_DAYS", "28")) - 1)
    params = urllib.parse.urlencode({
        "ids": "channel==MINE",
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "metrics": "views,estimatedMinutesWatched,averageViewDuration,likes,comments,subscribersGained,shares",
        "dimensions": "video",
        "sort": "-views",
        "maxResults": "200",
    })
    headers = {"Authorization": f"Bearer {token}"}
    analytics = request_json(
        "https://youtubeanalytics.googleapis.com/v2/reports?" + params,
        headers,
    )
    headers_meta = analytics.get("columnHeaders", [])
    indexes = {col["name"]: i for i, col in enumerate(headers_meta)}
    rows = analytics.get("rows", [])
    ids = [str(row[indexes["video"]]) for row in rows if "video" in indexes]
    metadata = {}
    for offset in range(0, len(ids), 50):
        batch = ids[offset:offset + 50]
        if not batch:
            continue
        q = urllib.parse.urlencode({"part": "snippet,contentDetails", "id": ",".join(batch)})
        result = request_json("https://www.googleapis.com/youtube/v3/videos?" + q, headers)
        for item in result.get("items", []):
            metadata[item["id"]] = item

    labels = load_labels()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            video_id = str(row[indexes["video"]])
            item = metadata.get(video_id, {})
            snippet = item.get("snippet", {})
            stats = {name: row[idx] for name, idx in indexes.items() if idx < len(row)}
            duration_seconds = None
            iso_duration = item.get("contentDetails", {}).get("duration", "")
            if iso_duration:
                import re
                match = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", iso_duration)
                if match:
                    d, h, m, s = (int(x or 0) for x in match.groups())
                    duration_seconds = d * 86400 + h * 3600 + m * 60 + s
            avg_duration = float(stats.get("averageViewDuration", 0) or 0)
            label = labels.get(video_id, {})
            writer.writerow({
                "video_id": video_id,
                "title": snippet.get("title", video_id),
                "format": label.get("format", "unclassified"),
                "topic_pillar": label.get("topic_pillar", "unclassified"),
                "published_at": snippet.get("publishedAt", ""),
                "views": int(float(stats.get("views", 0) or 0)),
                "impressions": "",
                "ctr": "",
                "avg_view_duration_seconds": round(avg_duration, 2),
                "avg_percentage_viewed": round(avg_duration / duration_seconds, 4) if duration_seconds else "",
                "likes": int(float(stats.get("likes", 0) or 0)),
                "comments": int(float(stats.get("comments", 0) or 0)),
                "subscribers_gained": int(float(stats.get("subscribersGained", 0) or 0)),
                "estimated_minutes_watched": round(float(stats.get("estimatedMinutesWatched", 0) or 0), 2),
                "shares": int(float(stats.get("shares", 0) or 0)),
            })
    print(f"Fetched {len(rows)} videos for {start} through {end}.")
    print(f"Analytics CSV written to {OUT.relative_to(ROOT)}.")
    if not rows:
        print("No video rows were returned for this date range.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"GeoVerse Growth Bot failed: {exc}", file=sys.stderr)
        raise
