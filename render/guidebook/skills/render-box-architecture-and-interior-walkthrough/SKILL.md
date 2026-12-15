---
name: render-box-architecture-and-interior-walkthrough
description: Show a building or a room before it exists - a set of interior or exterior stills, a slow camera walkthrough of 20 to 40 seconds, a day and night pair, a renovation before and after, an isometric cut-away or a concept massing view - built at real scale from a plan, a list of room sizes or a description. Use it for "show my client what this house will look like", "a 30-second walkthrough of this apartment from the floor plan", "three stills of the kitchen redesign", "turn this room sketch into a cute isometric cut-away", "the same room in the morning and at night". Not for a place with no building design to communicate, a product on a set, or a filmed location with added elements.
---

# Architecture and interior walkthrough

Use it when a building design has to be communicated. Send a place with no design behind it to `render-box-environment-and-diorama`, a product on a set to `render-box-product-ad`, a filmed location with added elements to `render-box-vfx-shot-on-footage`, and a game level kit to `render-box-3d-game-ready-model-and-prop`.

## What done looks like

- Three to five stills, 3840x2160 or 3000x2000 PNG, one per key view (entrance, main room wide, detail, exterior).
- One walkthrough of 20 to 40 seconds, 1920x1080 at 24 or 30 fps, H.264; a 1080x1920 cut when it sells on social feeds.
- Optional: a day and night pair on the same path, an isometric cut-away still, a plan image with the camera route.
- Real-world scale: doors 2.0 to 2.1 m, ceilings 2.4 to 3.0 m, counters 0.9 m.
- Verticals vertical within 0.5 degrees in stills. Windows clipped to white over no more than 2 percent of the frame.
- The camera at eye height (1.5 to 1.65 m), moving no faster than 1 m a second, with no geometry crossing its path and no missing textures.

## Define the look first

1. **Goal and audience:** sell, get approval or explore options; a client, a buyer, a planning board.
2. **The source of truth for dimensions:** a plan image, a list of room sizes, a CAD file or a description. Ask for any missing overall dimension and state every assumed one.
3. **The style:** Photoreal 3D by default; Isometric and miniature for cut-aways; Stylized 3D, Toon and cel, or Pen-and-ink and engraving for concept stages.
4. **Time of day and season;** the sun direction from the building's orientation when known.
5. **The material and furniture schedule:** floor, walls, ceiling, joinery and key furniture, each with a colour and a finish.
6. **The shot list:** stills (position, lens 18 to 35 mm, target) and the route as ordered waypoints with seconds per leg (about 6 seconds a move).
7. **From the person:** plans or dimensions, references, any branded finishes.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Photoreal 3D, sub-look Archviz interior: goal: A 10-second daylight walk through a living room that reads as a photograph · look: vertical lines are vertical in every frame; The window is the brightest area in frame; Lens is 18 to 24 mm and the camera is 1.2 to 1.5 m high; Every hard edge carries a small bevel highlight; Camera speed stays under 1 m per second · fixed: what the person supplied (product, logo, footage, words, data) · checks: `media.probe`: frame size and frame count as briefed; `measure.visual` of a 256-sample frame against the same frame at 1024 samples: same, min_ssim 0.95; `measure.visual` first frame against last: changed, min_changed 0.05; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 60, 120, 180 and 240 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-architecture-and-interior-walkthrough`; the style file, here `docs/styles/photoreal-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-join-subtitles-package` (for `media.probe`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with architecture and interior walkthrough"}`; `docs_list {q: "what number passes for architecture and interior walkthrough"}`; `docs_list {q: "what should I do first on architecture and interior walkthrough"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/build_room.py` · `src/camera_path.json` · `assets/plan.png`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/build_room.py", frame_start: 1, frame_end: 240, samples: 16}` as saved in the recipe; it writes frames. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 60, 120, 180 and 240: `media.probe` gives the briefed frame size and count; `measure.visual` of frame 1 against frame 240, expect changed, min_changed 0.05; at the last rung a 256-sample frame against the same frame at 1024 samples, min_ssim 0.95. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey walls, floor and openings from the plan, check: room sizes match the plan within 2 cm · 2 sky and sun through the window, check: the sun patch falls where the briefed hour puts it; no blown window · 3 materials with roughness variation (lookup), check: no surface reads as flat plastic at frame 120 · 4 furniture and small props (lookup), check: scale reads: a chair seat near 0.45 m · 5 camera path with eased start and stop (lookup), check: no move starts or stops abruptly; the camera clips no wall · 6 denoise and final samples (lookup), check: 256 against 1024 samples, min_ssim 0.95. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for mood stills and early concepts. Not for a walkthrough whose dimensions must be right: use the code route (the 3D model). Hosted route: concept stills (image from text or references) > approved look > walkthrough in Blender.

## Steps

1. **Plan to data.** Write `plan/rooms.json`: walls as line segments with thickness and height, openings with sill and head heights, room names. From a plan image, read the dimensions and trace the walls into this file. Draw the plan back with `svg.render` and compare it with the source side by side.
2. **Shell.** `scene/build_shell.py` builds walls, slabs, ceilings and openings from the rooms file, in metres. Render a clay top view and two eye-level views with `blender.preview` at 8 samples and run `blender.check`. Wrong proportions: correct the rooms file on a branch, never the mesh by hand.
3. **Cameras first.** `scene/cameras.py` holds the still cameras and the route (a curve at 1.6 m, a camera following it, a target empty for the look direction). Preview every 24th frame in clay; check composition, door clearances and whether the route reads. Keep verticals straight with lens shift, not a tilted camera.
4. **Furnish.** `scene/dress.py` places library models found with `library_search` and casework at real sizes, snapped to floors and walls; `cad.build` makes exact joinery and fittings. Dress only what the cameras see.
5. **Materials.** `scene/materials.py`: library sets or `material.synth`, with tiling sized in metres (floorboards 0.12 to 0.2 m wide, tiles at their real size). Preview one still per room at 16 samples and look for visible repeats.
6. **Light.** `scene/light.py`: sky and sun for the chosen hour, area lights at the windows, practical lamps with blackbody colours, the AgX view. Check window exposure, dark corners and colour balance. A second time of day is a branch.
7. **Final stills** with `blender.render` at 256 to 512 samples, denoise on.
8. **Final walkthrough** with `blender.render` at 1080p, 128 to 256 samples, the whole frame range in one call. Look at the first, middle and last frame of every leg, then encode with `ffmpeg.run`.
9. **The view outside:** an HDRI visible to the camera, or a backdrop plane with a photograph of the site.
10. **Sound and delivery:** room tone and soft music, a simple grade, then `media.verify` and `media.probe` on every deliverable.

A worked source-only world for the smallest version is in `examples/common/grid/architecture-and-interior-walkthrough/` (written from reading, not run).

## Add complexity in this order

1. A clay shell with correct dimensions and one still camera.
2. The camera route in clay.
3. Key furniture as boxes, then real models.
4. Floor, wall and ceiling materials.
5. Daylight: sun, sky, window lights.
6. Practical lamps and a night version.
7. Small props, plants, textiles and imperfections.
8. The view through the windows.
9. People as still figures or silhouettes for scale.
10. Depth of field and focus pulls.
11. Sound, grade, titles and a plan inset.

## Sub-kinds

- **Interior stills set:** skip the route; spend samples on 4K stills.
- **Real-estate walkthrough:** the full path, a vertical cut, each room named on screen.
- **Exterior and site flyover:** terrain and neighbouring massing; the camera on an arc at 20 to 60 m.
- **Isometric cut-away:** an orthographic camera and two walls removed.
- **Concept massing:** a clay or pen-and-ink render of volumes only.
- **Day to night:** render the path twice with identical cameras and dissolve.
- **Renovation before and after:** two versions of the rooms file and materials on the same cameras, shown as a wipe.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | The default: real scale, daylight through windows, level camera at eye height, AgX. | No parametric room, door, window or cabinet generator in the image; plans are traced by hand into data. |
| Isometric and miniature (`isometric-and-miniature`) | core | Cut-away rooms and floor-by-floor views; the most watched tutorial style in this row. | No parametric room generator; furniture must come from the library. |
| Stylized 3D (`stylized-3d`) | works | Concept-stage rooms with chunky furniture and a planned palette; scale may be pushed, plan stays true. | No parametric room generator. |
| Toon and cel (`toon-and-cel`) | works | Flat-tone presentation boards; lines on wall edges and furniture, two tones per surface. | EEVEE is not offered, so shared toon shaders do not run; Freestyle cost unmeasured. |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Retro-game houses and rooms; popular as nostalgic bedroom scenes more than client work. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Architect competition boards: soft washes over a clay render with pencil lines. | No watercolour or gouache filter operation tied to depth and edges. |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Early-design perspective sketches generated from the massing model. | Closed on paper by the Croquis extension (stills; its animation operator is modal and untested). |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Technical ink elevations and sections with sparse hatching; a classic architecture presentation look. | Hatching from tone is still a script; contours as SVG come from the Freestyle SVG Exporter once added. |
| Flat vector (`flat-vector`) | works | Floor plans, axonometric diagrams and real-estate listing graphics. | Closed on paper by Ichno and VecBake (neither in the image). |
| Motion graphics (`motion-graphics`) | works | Animated floor plans, area labels and route lines laid over or between rendered views. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-line elevations and axonometric plots; pairs with pen plotter output. | Closed on paper by the Freestyle SVG Exporter extension (not in the image, not run). |
| Limited palette and noir (`limited-palette-and-noir`) | works | Night interiors with one practical light and hard shadows; moody stills. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Mid-century house photographed as if on slide film; popular for nostalgic rooms. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | A proposed building or extension set into a filmed street or garden. | No one-step plate compositing operation with holdouts. |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | Scan the existing room, then show the renovation inside it. | Splats ignore scene lights, so new objects must be lit to match by hand. |
| Anime (`anime`) | rare | Painted-background rooms as seen behind anime characters; mostly a still. | Anime background painting look needs a paint-over step not available as an operation. |
| Hand-painted 3D (`hand-painted-3d`) | rare | Cosy game-art rooms with painted light; a portfolio piece, not a client walkthrough. | Painted textures per asset are manual; no brush-stroke operation. |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Paper-model houses and card maquettes; collage for concept boards with cut-out people. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Parametric facades and impossible spaces as art pieces rather than client work. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Glass pavilions and pools; used for hero stills of glazing. | Caustics through large glazing are slow in Cycles. |
| Pixel art (`pixel-art`) | rare | Pixel isometric rooms for games and social posts. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | One-bit architectural stills as posters; little walkthrough demand. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Signed-distance buildings and endless corridors written as one shader. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Only as a found-tape framing. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Megastructure sub-look indoors. | nothing |

No fit: 2D cut-out and rigged puppet, Kinetic typography, Glitch, CRT and Y2K screen.

## Sound

Calm bed (piano, pads), room ambience that changes with each space, footsteps optional, no voice or a soft narrator; -16.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Scale | `blender.check` and the rooms file | doors 2.0 to 2.1 m, ceilings 2.4 to 3.0 m, counters 0.9 m |
| Verticals | a look at wall edges in stills | within 0.5 degrees |
| Windows | clipped pixels in a `sandbox.run` script | no more than 2 percent of the frame |
| Camera | the route file | 1.5 to 1.65 m high, at most 1 m a second |
| Files | `media.verify`, `media.probe` | decode, sizes and lengths as planned |

Nothing here was rendered for this skill: sample counts and exposure limits are starting values.

## Not available yet

- Parametric rooms, doors, windows, stairs and cabinets from one call; write them in the shell script.
- Real terrain and building footprints for a named site.
- Reading a CAD or building-model file into the rooms file, and collision-free camera placement by tool.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, `src/building.py` and `look.md` · check: the target is written first, for example a 30 s walkthrough at eye height with verticals straight; `world_files` lists every path the recipe names · search: "architecture walkthrough", "architecture"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: time of day, materials and lens in `look.md` · search: "define the look", "interior"
3. **Build to scale** · ops `blender.check` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: dimensions match the drawings · search: "to scale", "drawings"
4. **Camera path** · ops `blender.preview` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: eye height and slow moves · search: "camera path", "walkthrough"
5. **Lay out the parts on trunk** · ops `blender.render` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `blender.preview` · world `world_branch {world_id, name}` per part: `shell`, `furniture`, `lighting` · check: `shell` writes `src/pieces/shell.py` (walls, floors and openings); `furniture` writes `src/pieces/furniture.py` (furniture); `lighting` writes `src/pieces/lighting.py` (light fixtures and sun); each passes its own check alone · search: "walkthrough", "interior"
7. **Assemble by merge** · ops `blender.render` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge rooms"
8. **Branch and compare** · ops `blender.preview` · world `world_branch {world_id, name}` per alternative (two times of day), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "daylight"
9. **Verify** · ops `measure.layout`, `media.verify` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "architecture walkthrough delivery", "render"
### Assemble by merge
Merge shell, then furniture, then lighting. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a dimension is the drawings' and trunk's: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two times of day) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
