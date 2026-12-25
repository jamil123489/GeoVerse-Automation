#!/usr/bin/env python3
"""Build the editorial pack, terrain mesh, contour data and Blender flyover."""
import argparse, json, subprocess, sys
from pathlib import Path


def run(cmd):
    print("+", " ".join(map(str, cmd)))
    subprocess.run(list(map(str, cmd)), check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("--out", type=Path, default=Path("output/episode"))
    p.add_argument("--max-size", type=int, default=200)
    p.add_argument("--vertical-exaggeration", type=float, default=1.0)
    p.add_argument("--contour-interval", type=float, default=200.0)
    p.add_argument("--seconds", type=int, default=12)
    p.add_argument("--fps", type=int, default=25)
    p.add_argument("--resolution", type=int, default=1920)
    p.add_argument("--blender", default="blender")
    p.add_argument("--narration", type=Path, help="Optional recorded Dari narration WAV/MP3")
    p.add_argument("--music", type=Path, help="Optional licensed music bed")
    p.add_argument("--burn-subtitles", action="store_true", help="Burn English SRT subtitles into the final video")
    a = p.parse_args()
    run([sys.executable, "episode_pack.py", a.project, "--out", a.out])
    data = json.loads(a.project.read_text(encoding="utf-8"))
    dem = data.get("assets", {}).get("dem_path")
    if not dem:
        raise SystemExit("Set assets.dem_path in the episode project JSON.")
    dem = Path(dem)
    if not dem.is_file():
        raise SystemExit(f"DEM not found: {dem}. Add your licensed GeoTIFF first.")
    terrain_dir = a.out / "terrain"
    terrain_dir.mkdir(parents=True, exist_ok=True)
    title = data.get("episode", {}).get("title_en", "GEOVERSE TERRAIN")
    run([sys.executable, "build_terrain.py", dem, "--out", terrain_dir,
         "--max-size", a.max_size, "--vertical-exaggeration", a.vertical_exaggeration,
         "--title", title])
    run([sys.executable, "contours.py", dem, "--out", terrain_dir / "contours.geojson",
         "--interval", a.contour_interval])
    video = a.out / "geoverse-flyover.mp4"
    run([a.blender, "-b", "-P", "blender_scene.py", "--", "--mesh",
         terrain_dir / "terrain.obj", "--metadata", terrain_dir / "terrain-metadata.json", "--contours", terrain_dir / "contours.geojson",
         "--output", video, "--seconds", a.seconds, "--fps", a.fps,
         "--resolution", a.resolution])
    final_video = video
    if a.narration or a.music or a.burn_subtitles:
        final_video = a.out / "geoverse-final.mp4"
        cmd = [sys.executable, "media_finish.py", video, "--out", final_video,
               "--subtitles", a.out / "subtitles-en.srt"]
        if a.narration:
            cmd += ["--narration", a.narration]
        if a.music:
            cmd += ["--music", a.music]
        if a.burn_subtitles:
            cmd += ["--burn-subtitles"]
        run(cmd)
    run([sys.executable, "quality_check.py", final_video, "--width", a.resolution])
    run([sys.executable, "youtube_package.py", a.project, "--out", a.out / "youtube"])
    print("Production pipeline finished. Review all source, license and editorial checks before publication.")


if __name__ == "__main__":
    main()
