# GeoVerse geography source data

Place user-reviewed source datasets in this directory, for example:

- `afghanistan_boundary.gpkg` — current boundary, with a layer named `Afghanistan`.
- `historical/` — separate date-specific historical boundary layers and source notes.
- `elevation/` — DEM rasters with their original metadata.

Do not commit a boundary until its publisher, dataset date, licence, CRS and intended use have been checked. Keep source data unmodified; export working copies from QGIS.

For the current-boundary validator, run the manual GitHub Actions workflow **GeoVerse GIS Boundary Validation** and supply the exact source title, URL, date and licence. The default input path is `data/geography/afghanistan_boundary.gpkg`.

Large source datasets may exceed GitHub's ordinary file limits. Use Git LFS or keep them outside the repository and run the validator locally. Do not upload restricted or unlicensed data.
