# GeoVerse QGIS preparation pipeline
# Run inside the QGIS Python Console:
# exec(compile(open(r"gis/qgis/geoverse_qgis_pipeline.py", encoding="utf-8").read(),
#              "geoverse_qgis_pipeline.py", "exec"))
#
# Optional: set GEOVERSE_ROOT to the cloned GeoVerse-Automation directory.
# This script does not invent or download historical borders. Load only
# source-backed layers before running it.

from pathlib import Path
import os
from qgis.core import (
    QgsProject, QgsVectorLayer, QgsCoordinateReferenceSystem,
    QgsVectorFileWriter, QgsWkbTypes, QgsFillSymbol, QgsLineSymbol,
    QgsMarkerSymbol, QgsSingleSymbolRenderer, QgsCoordinateTransform
)

ROOT = Path(os.environ.get("GEOVERSE_ROOT", Path.cwd())).resolve()
OUT = ROOT / "output" / "afghanistan-history" / "gis-export"
OUT.mkdir(parents=True, exist_ok=True)

project = QgsProject.instance()
project.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))

report = []
exported = 0

for layer in project.mapLayers().values():
    if not isinstance(layer, QgsVectorLayer) or not layer.isValid():
        continue

    # Keep a visible, consistent editorial style in the QGIS project.
    geom = layer.geometryType()
    if geom == QgsWkbTypes.PolygonGeometry:
        symbol = QgsFillSymbol.createSimple({
            "color": "190,145,65,65",
            "outline_color": "238,190,103,230",
            "outline_width": "0.55"
        })
    elif geom == QgsWkbTypes.LineGeometry:
        symbol = QgsLineSymbol.createSimple({
            "line_color": "72,196,190,235",
            "line_width": "0.75"
        })
    else:
        symbol = QgsMarkerSymbol.createSimple({
            "name": "circle", "color": "244,177,73,230",
            "outline_color": "255,245,220,255", "size": "2.0"
        })
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))

    invalid = 0
    for feature in layer.getFeatures():
        if feature.hasGeometry() and not feature.geometry().isGeosValid():
            invalid += 1

    # Use EPSG:4326 for web-map interchange. Reprojection is explicit.
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GeoJSON"
    options.fileEncoding = "UTF-8"
    target_crs = QgsCoordinateReferenceSystem("EPSG:4326")
    options.ct = QgsCoordinateTransform(layer.crs(), target_crs, project.transformContext())
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in layer.name())
    target = str(OUT / (safe_name + ".geojson"))
    result = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer, target, project.transformContext(), options
    )
    if result[0] == QgsVectorFileWriter.NoError:
        exported += 1
        report.append(f"OK | {layer.name()} | {layer.featureCount()} features | invalid geometries: {invalid} | {target}")
    else:
        report.append(f"ERROR | {layer.name()} | {result}")

project.setTitle("GeoVerse | Afghanistan Historical GIS")
project.setFileName(str(ROOT / "gis" / "qgis" / "GeoVerse-Afghanistan.qgz"))
project.write()

print("\n".join(report))
print(f"\nExported {exported} vector layers to {OUT}")
print("IMPORTANT: inspect invalid geometries and source/date/CRS metadata before animation.")
