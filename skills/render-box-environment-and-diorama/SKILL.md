---
name: render-box-environment-and-diorama
description: Build a place with no characters - a landscape, a forest clearing, a street, a room as a mood piece, a floating island or a bounded diorama block - as one hero still and one slow camera move or seamless loop. Use it for "a cosy forest cabin scene with a slow push", "a floating island diorama that loops", "a desert canyon at sunset for my title background", "a low-poly city block I can orbit", "a moody alley at night". Not for a building shown to a client, a place that only serves a story, a single prop, 2D tile sets or a scanned real place.
---

# Environment and diorama

Use it when the place itself is the subject. Send a building design shown to a client to `render-box-architecture-and-interior-walkthrough`, a place that serves characters to `render-box-short-film` or `render-box-scene-with-people`, a single prop to `render-box-3d-game-ready-model-and-prop`, and tiles for a 2D game to `render-box-2d-sprite-tileset-and-ui-kit`.

## What done looks like

- One hero still, 3840x2160 PNG (square or 4:5 for a diorama block).
- One shot of 5 to 12 seconds with a single slow camera move or a seamless loop, 1920x1080 at 24 fps, MP4; vertical on request.
- Optional: a turntable of the block, a layered parallax version, the scene source for reuse.
- Checks passed: a focal point that still reads at 160 px wide; three depth layers (foreground, subject, background) separable by value or colour; no repeated instance visible as a pattern; a loop whose frame after the last matches the first within noise; ground contact everywhere; polygon and instance counts that render inside the time budget.

## Define the look first

- **The place in one sentence,** with time of day, weather and mood.
- **Style:** core choices are Photoreal 3D, Stylized 3D, Low poly, voxel and PS1 retro, Isometric and miniature, and Paper, collage, clay and stop-motion.
- **Bounds:** an open landscape seen from one camera, or a diorama block with cut sides. Give the size in metres.
- **Focal point** and the path the eye takes to it.
- **Palette:** sky, ground, vegetation, accent.
- **The one moving element** (water, leaves, smoke, clouds, a light) and the camera move.
- **Budget:** which things are hero objects (modelled), which are scattered (instanced), which are backdrop (a painted or HDRI sky).
- **From the person:** references, any required landmark, the aspect ratio.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Photoreal 3D, sub-look Natural environment: goal: A dawn valley with mist, seen in one slow push-in · look: far ridges are lighter and bluer than near ones; Sun elevation is under 25 degrees; No two neighbouring trees are identical; The ground has no floating objects; One focal object takes 25 to 40 % of the frame · fixed: what the person supplied (product, logo, footage, words, data) · checks: `media.probe`: frame size and frame count as briefed; `measure.visual` against the same frame without the haze volume: changed, min_changed 0.1; `measure.visual` first frame against last: changed, min_changed 0.03; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 60 and 120 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-environment-and-diorama`; the style file, here `docs/styles/photoreal-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-join-subtitles-package` (for `media.probe`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with environment and diorama"}`; `docs_list {q: "what number passes for environment and diorama"}`; `docs_list {q: "what should I do first on environment and diorama"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.py` · `src/scatter.json` · `assets/sky.exr`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/scene.py", frame_start: 1, frame_end: 120, samples: 16}` as saved in the recipe; it writes frames. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 60 and 120: `media.probe`: frame size and count as briefed; `measure.visual` with and without the haze, expect changed, min_changed 0.1; frame 1 against frame 120, min_changed 0.03. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey terrain, check: a 2 m marker looks 2 m; the horizon is level · 2 sun and sky, check: sun direction as briefed; shadows share one direction · 3 scatter of three tree variants (lookup), check: no two neighbouring trees identical; none floats · 4 haze (lookup), check: haze changes the frame by 0.1 or more; depth reads in three bands · 5 focal object and camera move (lookup), check: the eye finds the focal object first; the move changes the frame by 0.03. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for painted or photographic places and plates. Not for a small world that must turn on a base with consistent geometry: use the code route (3D scene). Hosted route: place stills or plates (image or video from text) > approved look > 3D build where it must turn.

## Steps

1. **Plan.** Write `plan/scene.md` and `plan/layout.json`: ground extent, focal point, camera position and lens, and zones (path, water, forest, rocks) as polygons. Render the layout as a top-view SVG with `svg.render` and check it against the brief. When the diorama must sit in or match a reference photograph, read that photograph's camera with `image.calibrate` and copy its roll, pitch and fov_y_deg into the layout's camera before blocking; a camera guessed by eye puts the horizon in the wrong row and every scattered object reads at the wrong scale.
2. **Blocking.** `scene/block.py`: the ground as a plane or coarse terrain, big shapes as boxes and cones, the camera and its move. Render in clay with `blender.preview {script, samples: 8}`. Judge silhouette, depth layers and the focal point at thumbnail size. Try two or three compositions here; it is the cheapest place to choose.
3. **Terrain.** `scene/terrain.py`: a height field from layered noise shaped by the zones (flatten paths, carve water), optionally eroded. Preview. Look for scale (features too small or too regular) and whether the camera still sees the focal point.
4. **Hero objects.** Model or generate the two to five things the eye lands on (a cabin, a tree, a bridge), or take library models (`library_search`). Preview close.
5. **Scatter.** `scene/scatter.py`: Geometry Nodes instancing on points by zone and slope (trees on flat ground, rocks on steep ground, grass near the camera only), random rotation, scale 0.7 to 1.3, two to four variants of each asset. Look for visible repetition, floating instances and frame time; lower the density if a preview frame takes too long.
6. **Materials.** The ground blends by slope and height (grass to dirt to rock) with geometry and noise masks; `material.synth` makes tiling sets; non-photoreal looks follow the style file's material rules.
7. **Light and atmosphere.** Sun and sky for the hour, or an HDRI; one fog or mist layer for depth (a volume cube at density 0.005 to 0.03, or the Mist pass mixed in the scene's compositor); a rim light on the focal point. Judge value separation between the depth layers on stills.
8. **Motion.** The one moving element (keyed or noise-driven) and the camera move. For a loop, make every animated value periodic over the frame range. Preview every sixth frame.
9. **Final.** `blender.render` for the still at 4K and 256 to 512 samples, and for the shot at 1080p and 128 to 256 samples; `ffmpeg.run` joins the frames. Check the seam with `measure.visual {expect: "same"}` on the frame after the last against the first.
10. **Sound and delivery.** Ambience as below, then `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/environment-and-diorama/` (written from reading, not run).

## Add complexity in this order

1. Clay blocking with the camera and the focal point.
2. Terrain shape.
3. Hero objects.
4. Sun and sky.
5. Ground materials.
6. Scatter: large (trees, rocks), then medium (bushes), then small near the camera (grass, stones).
7. Atmosphere: fog, haze, light shafts.
8. Water.
9. The moving element and the camera move.
10. Small story details: a lit window, a path, footprints, a bird.
11. Depth of field, glare, grade, ambience.

## Sub-kinds

- **Open landscape:** terrain, erosion, sky and atmosphere carry the picture; scatter is sparse and far.
- **Forest or garden close-up:** dense scatter near the camera, strong depth of field.
- **Diorama block:** a bounded base with cut sides, orthographic or long lens, a turntable.
- **Floating island:** a block with a shaped underside, sky background, a slow bob loop.
- **Street or alley:** generated buildings, night light from practical sources, wet ground.
- **Interior room as a mood piece:** a room diorama without the dimension discipline of the architecture skill.
- **Game level beauty shot:** built from game-ready kits with simple lighting.
- **2.5D parallax scene:** painted (`matte.render`) or rendered layers moved at different speeds in a page with `web.capture`.
- **Pixel art scene:** render small, then pass every frame of the loop in one `image.pixel_clean {frames, mode: "convert", palette}` call so grid and palette hold; move parallax layers by whole pixels at integer speed ratios, so the loop length is the least common multiple of the layer widths.
- **Shader landscape:** `glsl.render` takes one fragment shader with no textures or buffers. Close a flight loop by sampling noise on a circle or travelling exactly one period of a tiling height function; drive sky, fog and terrain tints from one cosine palette.
- **Line-art landscape:** in `sandbox.run`, draw ridges front to back keeping a running maximum height per screen column, so a point is drawn only where it rises above it; scroll one ridge spacing per loop; render the SVG with `svg.render`.
- **Scanned set piece:** `blender.render {splats}` places a trained splat in the scene.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | Terrain, scatter and atmosphere carry it; variation and scale decide realism. | No terrain, erosion, tree or scatter generator is in the image; all are hand-written each time. |
| Stylized 3D (`stylized-3d`) | core | The top-voted kind on Reddit: huts, islands and villages with pushed shapes and soft light. | No generators in the image. |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | Low-poly islands and retro-console streets; a large, steady audience. | Camera-space vertex snapping is a node tree to write; affine warp only in the page route. |
| Isometric and miniature (`isometric-and-miniature`) | core | The diorama block itself: a bounded scene on a cut base, often looping. | No block or tile layout generator in the image. |
| Pixel art (`pixel-art`) | core | Pixel forest roads and parallax scenes score very high on Reddit. | Palette control across frames is a script. |
| Shader and generative (`shader-and-generative`) | core | Whole landscapes written as one fragment shader; a native form of this row. | nothing |
| Toon and cel (`toon-and-cel`) | works | Foliage shaded as one mass with transferred normals; skies as flat gradients. | EEVEE not offered; foliage toon shaders from tutorials need the Cycles substitute. |
| Anime (`anime`) | works | Anime-film backgrounds: towering clouds, saturated greens, painted light. | No painted-cloud or anime-sky generator. |
| Hand-painted 3D (`hand-painted-3d`) | works | Game-art scenes shown unlit so painted light is the look. | Painting light into textures is manual; no bake-and-paint operation. |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Matte-painted vistas with slight parallax from projected layers. | Camera projection of a painting onto geometry is a script, not an operation. |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Paper-layer landscapes and clay sets; depth comes from real layer spacing. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Engraved landscapes and map-like vistas; tone from line density. | Hatching is a script, not an operation. |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Layered parallax backgrounds for cut-out shows; flat pieces at several depths. | nothing |
| Flat vector (`flat-vector`) | works | Flat landscape illustrations with parallax; common as website hero loops. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Invented terrains of soft shapes and repeating forms; satisfying loops. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | One-bit landscapes with ordered dither; strong as loops. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Ridge-line terrain plots and contour maps as single-weight vector lines. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Night alleys and fogged streets in two or three colours. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Liminal and nostalgic places shot as if on old film or tape. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Set extension: a filmed foreground with a built or painted environment behind. | No one-step set-extension compositing operation. |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | A scanned real place as the set, flown through with a virtual camera. | Splats take no scene light; relighting them is not available. |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | Location sketches from a blocked scene; mostly stills. | Closed on paper by Croquis for stills. |
| Motion graphics (`motion-graphics`) | rare | Environments reduced to moving shapes as backgrounds for titles. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Crystal caves, ice and glossy water scenes. | Caustics are slow; liquid bakes are limited to checked dam-break style setups. |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Retro-future grids and wireframe horizons seen through a monitor. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Synthwave landscape in 3D. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Megastructure or bay. | nothing |

No fit: Kinetic typography.

## Sound

Layered ambience (bed, mid details, occasional near events) that loops; no music or a sparse one; -20 to -16. Build the layers with `sound.design` and `sound.patch`, and balance with `mix.build`.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Loop seam | `measure.visual`, frame after the last against the first | `expect: "same"` within noise |
| Focal point | the still scaled to 160 px wide | still reads |
| Fog density | volume cube | 0.005 to 0.03 |
| Scatter variation | scale 0.7 to 1.3, two to four variants | no visible pattern |
| Samples | `blender.render` | 256 to 512 for the still, 128 to 256 for the shot |
| Delivery file | `media.verify` | size, frame rate, duration |

Volume haze cost in Cycles is set by the volume bounces and step rate; lower them before lowering samples.

## Not available yet

- Terrain, erosion, tree, building and scatter generators as ready extensions or operations: write them as Geometry Nodes or mesh code in the scene script.
- Real-world terrain and street-map data: the worker has no internet, so data must arrive as a call input.
- Shader scenes that need textures, buffers or feedback from a previous frame.
- Blender EEVEE on GPU machines is being built; `blender.render` draws with Cycles today.

Procedure in the world tree: `procedure.md` beside this page.
