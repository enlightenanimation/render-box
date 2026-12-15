---
name: render-box-2d-sprite-tileset-and-ui-kit
description: Make a 2D game asset pack - character animation frames, a packed atlas with its data file, a tileset on a strict grid with a sample map, icons, and a UI kit with nine-slice pieces and button states - in one pixel size and one palette. Use it for "a pixel art character with idle, walk and attack", "a 16x16 tileset for a forest level", "a sprite sheet and JSON atlas for my Phaser game", "icons for 20 inventory items in one style", "a UI kit with buttons and a health bar". Not for 3D models, a playable game, a trailer or one illustration.
---

# 2D sprite, tileset and UI kit

Use it when someone wants 2D assets a game can load. Send 3D models with UVs to `render-box-3d-game-ready-model-and-prop`, a playable game to `render-box-interactive-piece`, a trailer to `render-box-game-trailer-and-store-capsule`, and a single illustration to `render-box-key-art-poster-and-cover-still`.

## What done looks like

- **Sprites:** per animation, frames at 1x as PNG with alpha; a packed atlas PNG and a data file (JSON hash by default); a GIF preview per animation; a contact sheet.
- **Tileset:** one PNG on a strict grid (16, 32 or 48 px), a tile index (which tile is which, with collision or terrain tags), and an example map image proving the tiles join.
- **UI kit:** each element as PNG (and SVG where vector), nine-slice pieces with their border sizes written down, button states (normal, hover, pressed, disabled), one sheet of everything.
- A mock screen with the assets in use. Makers sell packs with this picture.
- Checks passed: one pixel size and one palette across every file; every frame the same canvas size with a fixed anchor; loops close; no colour bleeding at atlas cell edges; tiles repeat without seams; the atlas data matches the image.

## Define the look first

Write `spec.json` before drawing anything:

- **Style and view:** Pixel art by default (Flat vector and Hand-painted are common for UI and mobile games); side, top-down three-quarter or isometric.
- **Cell size** (16, 32, 48, 64), **palette** (a named palette or a hex list of 8 to 32 colours), outline rule, light direction.
- **The list:** each character with its animations, frame counts and rates: idle 4 to 6 frames at 6 fps, walk 6 or 8 at 10, run 6 or 8 at 12, attack 4 to 6 with one held frame, hurt 2, death 5 to 7. Facing directions: 1 mirrored, 4 or 8.
- **Tiles:** terrain types, the autotile set to cover (the 16-tile edge set or the 47-tile blob set), decorations.
- **UI:** elements, states, target resolution.
- **Anchor:** feet centre for characters, centre for effects, top-left for tiles.
- **Target engine and atlas format,** padding and extrusion (1 px extrude plus 1 px padding by default).
- **From the person:** the game's view and resolution, any reference art, the engine.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Pixel art, sub-look Console 8-bit: goal: A 16 px character with idle, walk and jump · look: 16 by 16 cell; 3 colours plus transparent; Walk of 4 frames; Feet on one baseline; Flips for left and right · fixed: what the person supplied (product, logo, footage, words, data) · checks: colours per sprite 4 or fewer; baseline equal across frames; alpha only 0 or 255; then seen: it reads at phone size and nothing looks unfinished · judge at: the packed sheet and frames 0 to 3 of each animation · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-2d-sprite-tileset-and-ui-kit`; the style file, here `docs/styles/pixel-art.md`; `render-box-image-convert-vector` (for `image.sheet`); `render-box-lottie-thorvg` (for `sandbox.run`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with 2d sprite, tileset and ui kit"}`; `docs_list {q: "what number passes for 2d sprite, tileset and ui kit"}`; `docs_list {q: "what should I do first on 2d sprite, tileset and ui kit"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/kit.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {entry: "src/kit.py"}` as saved in the recipe; it writes the sheet, its data file and a report. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At the packed sheet and frames 0 to 3 of each animation: `measure.visual` of a tile against the same tile shifted one cell in a 3 by 3 grid, expect same (the seam test); from the report: 4 colours or fewer per sprite, alpha only 0 or 255, one baseline. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change. `image.palette_lock` counts every frame's pixels off the palette and compares the outline from frame to frame; `fix` snaps strays onto it.
**Ladder.** 1 kit spec: cell, palette, baseline, light, check: cell, palette, baseline and light are written down · 2 silhouettes in one colour at final size, check: each silhouette reads at final size on an `image.sheet` · 3 flat colours from the palette (lookup), check: 4 colours or fewer per sprite, all from the palette · 4 shading and highlights by the light rule (lookup), check: the highlight side follows the light rule on every sprite · 5 animation frames (lookup), check: one baseline across frames; the cycle reads at its rate · 6 packed sheet with data file and seam test (lookup), check: seam test passes; every data-file frame lies inside the sheet. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for character and prop art made from the character sheet. Not for the grid, frame counts, tiles that must meet or exact palettes: use the code route (pack, palette lock). Hosted route: character sheet > sprite art (image from references, transparent where offered) > palette lock and grid pack in Render Box. Chain: [render-box-character-sheet-from-references](../render-box-character-sheet-from-references/SKILL.md).

## Steps

1. **Spec** as above; get the person's yes on the list and the palette.
2. **Design sheet.** Make each character's base pose and the main tiles at 1x; enlarge 8x with nearest-neighbour scaling in the `sandbox.run` script; lay out with `image.sheet`. Look for a silhouette that reads at 1x, the palette in use and one light direction. Get a yes.
3. **Make frames** by one of four routes:
   - *By code* (`sandbox.run`, Pillow in palette mode): build the body from parts (head, torso, limbs) at whole-pixel offsets per pose. Walk: two contacts, down, passing and up, mirrored to 8 frames; arms opposite legs; head 1 px up and down; far limbs one ramp step darker.
   - *From a 3D turnaround:* `blender.render` with an orthographic camera at cell resolution, then `image.pixel_clean {frames, mode: "convert", cells, palette}` with every frame in one call.
   - *From a cut-out rig:* `puppet.render` at low resolution, then `image.pixel_clean`.
   - *From an image model's pictures:* every frame through `image.pixel_clean {mode: "recover"}` in one call, so they share one grid and one palette.
4. **Lock.** On every frame: unique colours inside the palette, alpha only 0 or 255, the same canvas size, a constant anchor column. Fix the generating script, never the outputs by hand.
5. **Preview loops.** Enlarge 4x and assemble each animation at its rate as a GIF with `ffmpeg.run`. Look for popping, sliding feet (a planted foot stays on the same pixel) and uneven timing.
6. **Tiles.** Base tiles first, then edges and corners. Compose a random map from the tile index in `sandbox.run` and check every join: the pixel rows on each side must be the intended neighbours. For isometric tiles with 2 to 1 pixel lines, set the camera 30 degrees above the horizon (60 from vertical); the true isometric angle gives jagged edges.
7. **UI.** Each frame piece is nine-slice: corners fixed, edges tile, centre fills; record the border sizes. Each button state changes one or two properties (pressed is 1 px down and darker).
8. **Pack.** Trim, extrude and pack frames into an atlas with its data file in a `sandbox.run` script (shelf packing is enough: sort by height, place in rows, write the JSON). Verify by cutting each frame back out and comparing it with its source.
9. **Mock screen** and contact sheet; package the pack with a licence note and a readme of sizes, rates, anchors and planted-foot frames.

A worked source for the smallest version is in `examples/common/grid/2d-sprite-tileset-and-ui-kit/` (written from reading, not run).

## Add complexity in this order

1. One character, idle only, one direction.
2. Walk, then the other actions.
3. More directions: mirror first, then the back and the side.
4. Tiles: one terrain, then transitions between two terrains.
5. Effects: hit, dust, projectile.
6. UI elements and icons.
7. Variants by palette swap: enemy colours, seasons.
8. Engine extras: collision boxes, terrain tags, animation tags in the data file.

## Sub-kinds

- **Character animation set:** the core case above.
- **Tileset:** grid discipline and seam tests dominate; include a sample map.
- **Top-down RPG set:** 4 or 8 directions, 3 or 4 frame walks, 16 or 32 px.
- **Platformer set:** side view, run and jump arcs, parallax backgrounds in 3 layers that tile horizontally.
- **Icon pack:** 16, 24 or 32 px, one light direction, 20 to 100 items on one sheet.
- **UI kit:** nine-slice frames, bars, buttons with states, a pixel or vector font; SVG pieces rendered with `svg.render`.
- **Effects sheet:** explosions, magic and smoke as 6 to 12 frame strips, often additive.
- **Isometric tiles:** 2 to 1 diamonds, 32 by 16 or 64 by 32 footprint; an orthographic tile at 16 to 32 samples renders well on a CPU machine.
- **Vector or hand-painted 2D set:** made larger (128 to 512 px), exported at 1x and 2x; no palette lock; rigged with a skeleton instead of frame by frame.
- **Sprite stacking:** slices of a voxel model offset to fake 3D (see the Low poly, voxel and PS1 retro style).

Prove a pack loads by running it in a small build with `interactive.play` when the person names an engine it supports.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Isometric and miniature (`isometric-and-miniature`) | core | Isometric tiles and buildings on a diamond grid. | no atlas packer; no map writer |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | Skeletal 2D characters: parts atlas plus bone animation, or baked frames. | no skeletal export format; rigs are hand-written |
| Flat vector (`flat-vector`) | core | Mobile-game art, icons and UI kits; nine-slice panels and button states. | no atlas packer |
| Pixel art (`pixel-art`) | core | The main cell: fixed grid and palette, walk and attack cycles, tiles that join, a packed atlas with data. | no atlas packer op; no generator of native-grid sprites |
| Stylized 3D (`stylized-3d`) | works | Pre-rendered 3D sprites: one model gives every direction and animation. | no atlas packer |
| Toon and cel (`toon-and-cel`) | works | Cartoon game characters rendered from a rig. | no atlas packer |
| Anime (`anime`) | works | Portraits and character sprites for visual novels. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Sprite stacking: horizontal slices of a voxel model drawn offset. | no slice exporter for sprite stacking |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Painted backgrounds and parallax layers for 2D games. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Doodle-style game art and UI. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | 1-bit packs are a store niche: two colours, pattern shading. | nothing |
| Shader and generative (`shader-and-generative`) | works | Procedural effect strips (fire, smoke, magic) and tiling textures made by code. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Handheld-console palettes; overlaps Pixel art with a stricter palette. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Pre-rendered realistic sprites for strategy games; uncommon now. | no atlas packer |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Paper-craft game art. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Rare. | nothing |
| Motion graphics (`motion-graphics`) | rare | Animated UI elements exported as strips or Lottie. | nothing |
| Kinetic typography (`kinetic-typography`) | rare | Bitmap fonts and distance-field font atlases for games. | no bitmap font generator in the image (fontbm, MIT, would close it) |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Glossy UI kits. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Vector-display style game art (thin glowing lines). | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Retro desktop UI kits. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | 16-bit sub-look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Interface kit suits the hologram sub-look. | nothing |

No fit: Abstract 3D motion design, Analog film and archive, Footage with VFX, Splat and scanned reality.

## Sound

None, unless a matching interface sound kit is asked for: 10 to 20 short sounds in one palette.

## Numbers that hold

| Check | How | Limit |
| --- | --- | --- |
| Palette | count unique colours per frame in the script | all inside the palette |
| Alpha | read the alpha channel | 0 or 255 only |
| Anchor | anchor column per frame | constant through a clip |
| Atlas round trip | cut each frame out by the data file | equal to its source |
| Tile seams | random map from the tile index | every join is an intended neighbour pair |
| Loop | first frame after the last | no pop |

## Not available yet

- An atlas packing operation with rotation and many engine formats: pack in a script.
- A sprite generator that draws native 16 to 64 px sprites from a prompt, and a tool that turns a layered character file into a rig and atlas.
- Reading or writing `.ase` layered files and `.tmx` maps.
- A per-tile normal-map render and a fixed pixels-per-unit sprite render with a yaw list: set these up in the Blender script.
- Palette dithering as an operation.

A puppet made for `puppet.render` plays live elsewhere through `puppet.export`: `format: "dragonbones"` for game
engines, `format: "lottie"` for pages and `lottie.render`.
