---
name: render-box-map-story-and-terrain-flythrough
description: Tell a journey or a place on a map - a camera flies over real-scale terrain or a globe, a route draws itself, places are pinned and named, and the story moves leg by leg - from elevation data, a route file or a sketch map. Use it for "animate our road trip on a map", "a flyover of the trail with the camp sites pinned", "zoom from the globe to our village", "a fantasy map with the heroes' route". Not for chart-led data stories, a place shown for itself without a route, or a building walkthrough.
---

# Map story and terrain flythrough

A journey or place told on a map: a camera flies over real-scale terrain or a globe, a route draws itself, places are pinned and named, and the story moves leg by leg, from elevation data or a sketch map. Send numbers explained with charts and maps over narration to `render-box-data-and-documentary-story`, a place shown for itself with no journey to `render-box-environment-and-diorama`, a building design to `render-box-architecture-and-interior-walkthrough`, and a static poster map to `render-box-key-art-poster-and-cover-still`.

## What done looks like

- A film of 15 to 60 seconds at 1920x1080 (and a 1080x1920 cut for social), 30 fps.
- Terrain at true relative scale (vertical exaggeration stated when used); a stated projection.
- A route that draws itself leg by leg, never ahead of the camera, ending at the last place.
- Pins and names placed within 1 percent of the frame width of their true projected positions.
- A legend or scale bar, and the data source on an end card.

## Define the look first

1. **The route:** ordered places with coordinates, or a GPX-like list of points.
2. **The ground:** a GeoTIFF elevation file or exported elevation tiles (`.mbtiles` or a zip of `z/x/y.png`, Terrarium or Terrain-RGB) read by `procgen.terrain` with `dem`, satellite or map imagery to drape, or `procgen.terrain` alone for invented lands; the CRS the file states.
3. **The camera:** height, pitch and pace per leg; globe-to-ground zooms.
4. **The words:** place names, dates, distances.
5. **The style:** Photoreal 3D or Painted for travel; Flat vector or Motion graphics for clean maps; Isometric for miniature worlds.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked: goal: a 10-second route drawing itself over shaded relief, three places pinned · look: hillshade with elevation tint; the route ahead of nothing; pins appear as the route reaches them · fixed: the places and their order · checks: the route end pixel lands on the last pin within 1 percent of width; `media.probe` size and count; `measure.visual` first against last: changed, min_changed 0.01 (a thin route over a still map changes about 1 to 2 percent of the frame) · judge at: frames 1, 150 and 300 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-map-story-and-terrain-flythrough`; the style file; `render-box-procedural` (for `procgen.terrain`); `render-box-blender`; `render-box-vision-measure`. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with map story and terrain flythrough"}`; `docs_list {q: "what number passes for map story and terrain flythrough"}`; `docs_list {q: "what should I do first on map story and terrain flythrough"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/take.py` or `src/scene.py` · `data/points.json` (pins and route) · `data/dem.tif` or `data/dem.mbtiles` · `data/imagery.mbtiles` · a note of where each file came from and its licence. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {runtime: "python", entry: "src/take.py"}` for 2D maps; `procgen.terrain {dem: "dem.tif", imagery: "imagery.mbtiles", points: "points.json", bbox: [w, s, e, n], cells: 256}` then `blender.render {script: "src/scene.py"}` (it imports `out/terrain.glb` and places the camera from `out/scatter.json`) for flights. To change a take, edit the source and save a new version, never new arguments.
**Judge.** The route end and every pin at their projected positions within 1 percent of width; `media.probe` size and count; `measure.visual` first against last, changed, min_changed 0.01. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 the flat map with route and pins, check: positions within 1 percent · 2 relief and tint, check: the scale bar is true · 3 the route drawing leg by leg (lookup), check: the line never runs ahead of its leg · 4 3D terrain and camera flight (lookup), check: the camera never dips under the ground · 5 names, end card and sound, check: names legible at 540 px. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: real-scale terrain and a true route. Not for a generator.

## Steps

1. **Places.** Longitude and latitude (or the elevation file's own x and y) in order into `data/points.json`: `{"pins": [{"name", "lon", "lat"}], "route": [[lon, lat], ...]}`.
2. **Ground.** Supply the elevation: a GeoTIFF, or elevation tiles exported beforehand (the render machine has no network, so a tile service is never fetched). `procgen.terrain` with `dem` reads it, crops it to `bbox`, resamples it to `cells` on the longer side at true ground scale and drapes `imagery` when given; or `procgen.terrain` alone for an invented land.
3. **Route.** The same call sets every pin at its sampled elevation and the route one point a raster pixel along the ground, in `out/scatter.json` scene metres; `terrain.track` presses ruts when a vehicle crosses soft ground. Reveal the route by distance, not by time alone.
4. **Camera.** Per-leg height and pace; ease at each place.
5. **Pins and names.** Appear when the route arrives.
6. **Render.** `sandbox.run` for 2D, `blender.render` for 3D; a flat or tilted map from offline tiles can be a MapLibre page (`vendor/maplibre/`, a `.pmtiles` input) captured with `web.capture`, the camera kept inside tiles loaded before the first `idle`.
7. **Deliver.** `ffmpeg.run`, `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/map-story-and-terrain-flythrough/`.

## Real ground from supplied files

- **Read the file first.** `procgen.terrain {dem, cells: 64}` once and read `out/terrain.json` `geo`: the CRS, `bounds_lonlat`, `elevation_range_m` and `nodata_share`. A range like -32768 or 9999 means no-data the file did not declare; a share above 0.05 means the crop runs off the data.
- **Crop before resampling.** `bbox` decodes only the chunks it crosses; a whole country at 256 cells loses every valley.
- **Tiles.** Export elevation tiles to an `.mbtiles` file or a zip of `z/x/y.png` and say `encoding` (`terrarium` or `terrain-rgb`) unless the MBTiles metadata names it; elevation tiles must be PNG (JPEG scrambles the encoded heights); the zoom chosen must be a whole rectangle of tiles.
- **One frame.** Everything placed later (camera keys, labels, extra pins) converts through `geo.scene`: x = (X - origin x) * metres a unit, z = -(Y - origin y) * metres a unit, north is -Z. Never re-project in the scene script.
- **CRS.** Geographic, Web Mercator and UTM convert to longitude and latitude; for any other CRS give pins and route as `{x, y}` in the file's own units, and reproject imagery to the elevation's CRS before the call.
- **Exaggeration.** `exaggeration` scales heights only; write it on screen when it is not 1.
- **Check.** Each pin's `elevation_m` against the file's own value at that place; the route's last point on the last pin; `drape.coverage` 1.0 (else the imagery does not cover the ground).

## Add complexity in this order

1. A flat map with the route.
2. Pins and names.
3. Shaded relief.
4. Route reveal per leg.
5. 3D terrain flight.
6. Globe zoom and end card.

## Sub-kinds

- **Road trip:** flat map, route and photos at each stop.
- **Trail flyover:** 3D terrain, draped route, camps pinned.
- **Globe to street:** a zoom through scales with labels changing.
- **Fantasy map:** painted parchment, invented terrain, a hero route.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | True materials and light, as if photographed; the route and places at true positions on a stated projection. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | An orthographic miniature on a base; the route and places at true positions on a stated projection. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | Soft washes over a clay render; the route and places at true positions on a stated projection. | nothing |
| Flat vector (`flat-vector`) | core | Flat shapes, exact labels; the route and places at true positions on a stated projection. | nothing |
| Motion graphics (`motion-graphics`) | core | Labels, arrows and values that build; the route and places at true positions on a stated projection. | nothing |
| Stylized 3D (`stylized-3d`) | works | Simplified forms and a planned palette; the route and places at true positions on a stated projection. | nothing |
| Toon and cel (`toon-and-cel`) | works | Flat tones with drawn outlines; the route and places at true positions on a stated projection. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted or voxel forms; the route and places at true positions on a stated projection. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Painted surfaces over the true forms; the route and places at true positions on a stated projection. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Card or clay pieces on held frames; the route and places at true positions on a stated projection. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A quick drawn line that boils; the route and places at true positions on a stated projection. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Ink contours with hatching from tone; the route and places at true positions on a stated projection. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words carry the piece; the route and places at true positions on a stated projection. | nothing |
| Pixel art (`pixel-art`) | works | A small grid and a fixed palette; the route and places at true positions on a stated projection. | nothing |
| Shader and generative (`shader-and-generative`) | works | One shader that draws the whole frame; the route and places at true positions on a stated projection. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-stroke lines a plotter could draw; the route and places at true positions on a stated projection. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two or three colours and hard shadow; the route and places at true positions on a stated projection. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | A film or archive print; the route and places at true positions on a stated projection. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Rendered elements set into filmed plates; the route and places at true positions on a stated projection. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | A scanned real place or object; the route and places at true positions on a stated projection. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | A broadcast tape look; the route and places at true positions on a stated projection. | nothing |
| Anime (`anime`) | rare | Cel shading with painted light; the route and places at true positions on a stated projection. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Pure form and motion; the route and places at true positions on a stated projection. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Glass and gloss surfaces; the route and places at true positions on a stated projection. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Two tones and a dot pattern; the route and places at true positions on a stated projection. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A broken screen signal; the route and places at true positions on a stated projection. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Panelled hard-surface forms; the route and places at true positions on a stated projection. | nothing |

No fit: 2D cut-out and rigged puppet.

## Sound

A travelling bed, a soft whoosh on each leg, place names spoken only when asked.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Position | projected point against drawn pin | within 1 percent of width |
| Route | drawn length against leg length | never ahead of the leg |
| Change | `measure.visual` | changed, min_changed 0.01 |
| Files | `media.verify` | decode, size, length |
| Ground | `out/terrain.json` `geo` | the CRS and bounds the file states; `nodata_share` under 0.05; `drape.coverage` 1.0 |

## Street networks (OSMnx)

For real streets, export the area as an `.osm` file before the call (the machine has no network) and pass it as an input. A `sandbox.run` bash entry reaches `/opt/tools/sci/bin/python` with OSMnx 2.2.0 (MIT): `G = ox.graph_from_xml("area.osm", simplify=True)` gives every street with its `name` and `length` in metres; `ox.plot_graph(G, show=False, save=True, filepath="out/streets.png", node_size=0)` draws it, and `ox.graph_to_gdfs(ox.project_graph(G))` gives the lines to write as SVG or GeoJSON for the page or the Blender scene. Check that every street you label is among the graph's edge names and that a route's summed `length` matches the distance printed on screen. `graph_from_place` and `graph_from_bbox` fetch from the internet and fail on the machine; clip the export to the frame's area first, as a whole city takes minutes.

## Not available yet

- Real building footprints for named places.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the route and `look.md` · check: the target is written first, for example the route draws itself over real-scale terrain in 20 s; `world_files` lists every path the recipe names · search: "map flythrough", "map story"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: map style and labels in `look.md` · search: "define the look", "map style"
3. **Terrain** · ops `procgen.terrain` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the terrain is at real scale · search: "terrain", "elevation"
4. **Route and camera** · ops `terrain.track` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the camera follows the route · search: "route", "flythrough"
5. **Lay out the parts on trunk** · ops `blender.render` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `procgen.terrain`, `terrain.track` · world `world_branch {world_id, name}` per part: `tile-west`, `tile-east`, `route` · check: `tile-west` writes `src/tiles/west.py` (the west tile); `tile-east` writes `src/tiles/east.py` (the east tile); `route` writes `src/route.json` (route and pins); each passes its own check alone · search: "terrain flythrough", "route"
7. **Assemble by merge** · ops `blender.render` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge tiles"
8. **Branch and compare** · ops `terrain.track` · world `world_branch {world_id, name}` per alternative (two camera heights), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "camera height"
9. **Verify** · ops `measure.visual`, `media.verify` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "map flythrough delivery", "render"
### Assemble by merge
Merge terrain tiles west to east, then the route; check that the tile edges meet after each merge. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a shared edge height is trunk's layout: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two camera heights) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
## Route length and camera paths (Turf)

In a `web.capture` page load `vendor/turf.min.js`; measure the route with `turf.length`, place the marker or camera at `turf.along(route, length * t / duration)` so it moves at constant ground speed, head it with `turf.bearing`, and smooth a jagged route with `turf.bezierSpline` first. Check: one degree of longitude on the equator measures 111.195 km. Source: https://github.com/Turfjs/turf (MIT).
