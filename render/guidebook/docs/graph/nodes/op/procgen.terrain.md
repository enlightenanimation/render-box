# procgen.terrain

Render Box operation · `op:procgen.terrain`

A landscape as a GLB (out/terrain.glb), generated or read from supplied map data.

- Source: ops.py (OPS['procgen.terrain'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: procgen.terrain, 程序化地形生成

## Guidance

A landscape as a GLB (out/terrain.glb), generated or read from supplied map data. Generated: fractal value noise (octaves, default 6) on cells by cells (default 128) over size_m (default 200) with height_m of relief (default 40), worn by erosion rounds (default 20) of stream-power incision, water gathered downhill cell by cell, and talus slumping where a slope passes talus (rise over run, default 0.8). Ground is coloured by height and slope. trees (default 200) and rocks (default 60) are scattered by Poisson-disc darts spacing_m apart (default 4) on slopes under max_slope_deg (default 30 for trees, 60 for rocks), low-poly, and their places written to out/scatter.json so blender.render can put library models there instead. seed fixes everything. Supplied (dem): real elevation instead of noise, from a GeoTIFF (.tif: classic or BigTIFF, strips or tiles, none, LZW, Deflate or PackBits, predictors 2 and 3, 8 to 64 bit samples, its GeoKeys and GDAL no-data) or from elevation tiles the call brings (.mbtiles, or a .zip of z/x/y.png; encoding terrarium or terrain-rgb, else the MBTiles metadata's own; zoom, default the deepest; a mosaic must be a whole rectangle). The render machine's network is closed, so a tile service is never fetched: export the tiles first and pass the file. bbox [west, south, east, north] crops (degrees when the CRS converts, else the file's own units) and only the crossing chunks are decoded; at most 8,192 by 8,192 pixels a read. The raster is resampled to cells (default 256) on its longer side at true ground scale (metres; Web Mercator shrunk by the cosine of latitude, degrees by the local metres a degree) with heights times exaggeration (default 1); erosion and scatter default to none. imagery (a GeoTIFF or image tiles) drapes its colours on the ground's vertices and writes out/drape.png, laid through longitude and latitude when its CRS differs. points (.json: pins [{name, lon, lat} or {name, x, y}] and route [[lon, lat], ...]) are set on the ground: each pin at its sampled elevation, the route one point a pixel, in out/scatter.json, so measure.visual can check they land where planned. Longitude and latitude convert for geographic CRSs, EPSG:3857 and UTM; any other CRS reads in its own coordinates. out/terrain.json gives geo: the CRS, the transform, native and longitude-latitude bounds, the elevation range, the no-data share, and the scene frame (origin, metres a unit, north is -Z), so anything placed later lands on the same ground. out/height.png is the heightfield, 16-bit. Best for a map story, a terrain flythrough or a route on real ground. Not for a dataset that is not a map (a NetCDF, HDF5 or DICOM volume): use data.read. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for generated eroded landscapes. Not for rooms: use procgen.room.

## Choice

- Best for: generated eroded landscapes
- Not for: rooms
- Instead: `procgen.room`
- Costs: cpu on cpu, start 45.0 s, 10 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['procgen.terrain'] guidance
- Evidence (costs, estimate): design estimate, not a live call: fractal noise, erosion rounds over 128 by 128 cells and the scatter darts
- Evidence (limits, row): ops.py OPS['procgen.terrain'] params and guidance
- Evidence (instead, row): ops.py OPS['procgen.room'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): ops.py row procgen.terrain: writes out/terrain.glb
- uses [JSON](../format/json.md) (`format:json`): ops.py row procgen.terrain: writes out/scatter.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row procgen.terrain: writes out/height.png
- uses [pin](../tool/pin.md) (`tool:pin`): ops.py row procgen.terrain: its guidance names pin

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-map-story-and-terrain-flythrough](../skill/render-box-map-story-and-terrain-flythrough.md) (`skill:render-box-map-story-and-terrain-flythrough`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Braun and Willett, A very efficient O(n) implicit and parallel method to solve the stream power equation (Geomorphology 2013)](https://doi.org/10.1016/j.geomorph.2012.10.008) · Reviewed 2026-12-14 · procgen.terrain wears noise by stream-power incision with D8 flow accumulation, the method this paper solves efficiently.
  **Limit** · An explicit, small-step version on one grid; no sediment deposit, rivers or lakes.
- [OGC GeoTIFF Standard 1.1 (19-008r4, published 2019-09-14)](https://docs.ogc.org/is/19-008r4/19-008r4.html) · Reviewed 2026-12-14 · procgen.terrain's dem reads the GeoKeys, ModelPixelScale, ModelTiepoint and ModelTransformation tags, and PixelIsPoint, into a pixel-corner affine and an EPSG code.
  **Limit** · Only geographic, Web Mercator and UTM convert to longitude and latitude; other CRSs read in their own coordinates.
- [Terrarium elevation tiles (Tilezen joerd)](https://github.com/tilezen/joerd/blob/master/docs/use-service.md) · Reviewed 2026-12-14 · Supplied Terrarium tiles decode as R \* 256 + G + B / 256 - 32768 metres; Terrain-RGB as -10000 + (R \* 65536 + G \* 256 + B) / 10.
  **Limit** · Tiles are never fetched: the call supplies them in an MBTiles file or a z/x/y zip.
