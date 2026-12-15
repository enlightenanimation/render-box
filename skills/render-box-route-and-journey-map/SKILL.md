---
name: render-box-route-and-journey-map
description: Make a route drawn over a map - a trip, a flight, a delivery route, a race course, a hiking trail, a supply chain - from GPX or GeoJSON, with places labelled, distances and times exact, as an animation and a still. Use it for "animate our road trip route", "a flight path animation from London to Tokyo", "a map of the race course", "show the delivery route on a map". Not for a narrated data or history map (render-box-data-and-documentary-story) or an interactive map (render-box-interactive-piece).
---

# Route and journey map

Use it when the line of a journey is the subject. A map that carries data or history over narration goes to `render-box-data-and-documentary-story`; a map people pan and click to `render-box-interactive-piece`.

## What done looks like

- An animation (1920x1080 or 1080x1920) where the line draws at the journey's own pace and the camera follows, plus a still of the whole route.
- Every place, distance and time equals `src/route.geojson` or the GPX, with units stated; the projection is named.
- Labels never overlap the line or each other; the map data credit is on screen.
- The basemap is open data (Natural Earth or OpenStreetMap with its credit).

## Define the look first

1. **`brief.md`:** the journey, the audience, where it is posted, the length.
2. **`route.geojson` or a GPX:** the track and the stops, with times when the pace matters.
3. **`look.json`:** the style, land and water colours, the route colour (the one accent), label type in 2 sizes.
4. **From the person:** the track, stop names, photos for stops, brand colours.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Painted, watercolour and matte, a road trip: goal: a viewer follows a seven-stop road trip and knows the distance of each leg · look: watercolour land and sea, one red route line, stop dots with serif labels in 2 sizes, camera eases from leg to leg · fixed: the track, the stop names and the leg distances · checks: `measure.layout` on the still and the end frame with a 5 % margin, 24 px labels, no overlap; leg distances read back equal the data; then seen: the line never jumps · judge at: 0, each stop's arrival and the last second · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-route-and-journey-map`; the style file, here `docs/styles/painted-watercolour-and-matte.md`; `render-box-pages` (for `web.capture`); `render-box-documents-diagrams` (for `svg.render`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with route and journey map"}`; `docs_list {q: "what number passes for route and journey map"}`; `docs_list {q: "what should I do first on route and journey map"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/route.geojson` · `src/map/index.html` · `src/map/basemap.svg` · `src/project.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture` of the page in `src/map/` for the film's length, as saved in the recipe; the page draws the projected line and moves the camera. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At 0, at each stop's arrival and at the last second: `measure.layout` on the frame's SVG (labels inside the margin, no overlap with each other or the line, minimum size, contrast); each leg's distance read back equals `src/route.geojson`; `media.verify` for length and size. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 the whole route as a still in grey on a plain basemap, check: every stop appears; the projection is named · 2 labels and distances, check: `measure.layout` passes; distances equal the data · 3 palette and basemap in the style (lookup), check: contrast passes; the route is the only accent · 4 the line draws on with the camera following, check: no jump between frames; pace follows the times · 5 photos or icons at stops (lookup), check: labels still pass · 6 music and the vertical cut, check: the vertical frame keeps every label inside. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the route and map must be true. Not for a generator.

## Steps

1. **Clean the track:** simplify the GPX or GeoJSON, keep stops and times, compute leg distances in `src/project.py`.
2. **Choose the projection** for the area (a conic for a country, Web Mercator only for city scale) and name it on the map.
3. **Draw the basemap** from open data as SVG, or, for a street or terrain basemap, from a `.pmtiles` archive sent
   as an input with MapLibre (`vendor/maplibre/maplibre-gl.mjs`, `vendor/maplibre/pmtiles.js`): read the archive The page library is maplibre-gl 6.18.0, vendored in the image.
   through `pmtiles.FileSource`, wait for the map's first `idle` before registering the timeline, and on each seek
   `jumpTo` the camera and call `map.redraw()`. Check that each stop's `map.project([lon, lat])` lands on its marker.
   Check an SVG basemap with `svg.render`.
4. **Place labels** beside each stop, away from the line; check the still with `measure.layout`.
5. **Animate** the line and camera in the page; capture with `web.capture`.
6. **Join and check** with `media.concat` and `media.verify`.

## Add complexity in this order

1. The whole route as a grey still.
2. Labels and distances.
3. Palette and basemap in the style.
4. The line drawing on with the camera.
5. Photos or icons at stops.
6. Music and other sizes.

## Sub-kinds

- **Trip or travel film:** stops with photos, days on a counter.
- **Flight path:** great-circle arcs, not straight lines.
- **Race or trail course:** elevation profile under the map.
- **Logistics or supply chain:** many routes, one colour a mode.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | A main route: a clear line over a readable map. Style step: blender.render (stylized materials). | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | A main route: a clear line over a readable map. Style step: kit.isometric. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | A main route: a clear line over a readable map. Style step: image.watercolour. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | A main route: a clear line over a readable map. Style step: image.hatch. | nothing |
| Flat vector (`flat-vector`) | core | A main route: a clear line over a readable map. Style step: svg.render. | nothing |
| Motion graphics (`motion-graphics`) | core | A main route: a clear line over a readable map. Style step: web.capture (eased motion page). | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | A main route: a clear line over a readable map. Style step: svg.strokes. | nothing |
| Analog film and archive (`analog-film-and-archive`) | core | A main route: a clear line over a readable map. Style step: image.film_look. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Works when the route stays the one accent and labels stay solid. Style step: blender.render (lit studio scene). | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works when the route stays the one accent and labels stay solid. Style step: blender.render (low-poly, nearest-neighbour textures). | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works when the route stays the one accent and labels stay solid. Style step: image.torn_edge. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works when the route stays the one accent and labels stay solid. Style step: image.boil. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Works when the route stays the one accent and labels stay solid. Style step: web.capture (type moved on word times). | nothing |
| Pixel art (`pixel-art`) | works | Works when the route stays the one accent and labels stay solid. Style step: image.pixel_clean. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works when the route stays the one accent and labels stay solid. Style step: image.dither. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works when the route stays the one accent and labels stay solid. Style step: image.palette_lock. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Works when the route stays the one accent and labels stay solid. Style step: video.corner_pin (graphics tracked onto supplied footage). | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | Works when the route stays the one accent and labels stay solid. Style step: splat.camera_path. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Works when the route stays the one accent and labels stay solid. Style step: blender.render (hard-surface). | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Works when the route stays the one accent and labels stay solid. Style step: glsl.render (scanlines and bloom). | nothing |
| Toon and cel (`toon-and-cel`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (toon shading). | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. Style step: image.anime_fx on the rendered frames. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. Style step: model.bake > blender.render. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. Style step: puppet.render. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (abstract forms). | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (glass and liquid shaders). | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. Style step: glsl.render. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Rare for this project type; no worked example was found. Style step: image.datamosh. | nothing |

## Sound

Music under the whole film; a soft cue at each stop.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Label size | `measure.layout` `min_font_px` | 24 px at posted size |
| Distances | read back | equal to the data, units stated |
| Margin | `measure.layout` `safe_margin` | 5 percent |
| Contrast | `measure.layout` `min_contrast` | at least 4.5 |

## Real streets under the route (OSMnx)

When the route follows real streets, read them from a saved `.osm` export with OSMnx in `/opt/tools/sci/bin/python`
(`ox.graph_from_xml`, then `ox.shortest_path(G, a, b, weight="length")` for the route between two nodes) and draw the
route over `ox.graph_to_gdfs(G)` lines. The distance you print is the sum of the route's edge `length` values, in
metres. No online lookup works on the machine: export before the call.

## Not available yet

- A label placer that avoids the line by itself: labels are placed by the page's own rules.
- Terrain from elevation data in 3D is built by hand in `blender.render` scenes.

## Route length and camera paths (Turf)

In a `web.capture` page load `vendor/turf.min.js`; measure the route with `turf.length`, place the marker or camera at `turf.along(route, length * t / duration)` so it moves at constant ground speed, head it with `turf.bearing`, and smooth a jagged route with `turf.bezierSpline` first. Check: one degree of longitude on the equator measures 111.195 km. Source: https://github.com/Turfjs/turf (MIT).
