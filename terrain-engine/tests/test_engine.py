import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

ROOT = Path(__file__).resolve().parents[1]


def make_dem(path):
    data = np.add.outer(np.arange(32, dtype="float32"), np.arange(32, dtype="float32"))
    with rasterio.open(path, "w", driver="GTiff", height=32, width=32, count=1,
                       dtype="float32", crs="EPSG:32642",
                       transform=from_origin(500000, 3900000, 30, 30), nodata=-9999) as dst:
        dst.write(data, 1)


def test_dem_to_obj_and_metadata(tmp_path):
    dem = tmp_path / "synthetic.tif"
    out = tmp_path / "terrain"
    make_dem(dem)
    subprocess.run([sys.executable, str(ROOT / "build_terrain.py"), str(dem),
                    "--out", str(out), "--max-size", "32"], check=True)
    obj = (out / "terrain.obj").read_text()
    meta = json.loads((out / "terrain-metadata.json").read_text())
    assert "v " in obj and "f " in obj
    assert meta["crs"] == "EPSG:32642"
    assert meta["elevation_max"] > meta["elevation_min"]
    contours = out / "contours.geojson"
    subprocess.run([sys.executable, str(ROOT / "contours.py"), str(dem),
                    "--out", str(contours), "--interval", "5"], check=True)
    geojson = json.loads(contours.read_text())
    assert geojson["type"] == "FeatureCollection"
    assert len(geojson["features"]) > 0


def test_episode_pack_and_youtube_metadata(tmp_path):
    project = tmp_path / "episode.json"
    project.write_text(json.dumps({
        "episode": {"id": "TEST-1", "title_en": "Test terrain", "description_en": "A test."},
        "scenes": [{"id": "S01", "duration": 3, "visual": "Terrain view",
                    "narration_fa": "آزمایش", "subtitle_en": "A test subtitle.",
                    "sources": [{"url": "https://example.org/data"}]}],
        "assets": {"dem_path": "unused.tif"}
    }), encoding="utf-8")
    out = tmp_path / "pack"
    subprocess.run([sys.executable, str(ROOT / "episode_pack.py"), str(project), "--out", str(out)], check=True)
    subprocess.run([sys.executable, str(ROOT / "youtube_package.py"), str(project), "--out", str(out)], check=True)
    assert (out / "subtitles-en.srt").exists()
    metadata = json.loads((out / "youtube-metadata.json").read_text())
    assert metadata["title"] == "Test terrain"
    assert "https://example.org/data" in metadata["description"]
