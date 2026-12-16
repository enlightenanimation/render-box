---
name: render-box-game-vfx-and-particle-effect
description: Make a short game effect - a hit spark, an explosion, a fire or smoke loop, a magic burst, a trail or an aura - as a flipbook sprite sheet with its frame data, a transparent frame sequence and a preview loop over dark and light grounds, with the loop seam measured. Use it for "a looping fire sprite sheet", "a hit effect for my game", "a magic spell burst as a flipbook", "smoke puff frames with alpha", "a pixel-art explosion". Not for a physical study with numbers (render-box-simulation-study), tiles and characters (render-box-2d-sprite-tileset-and-ui-kit) or an effect on filmed footage (render-box-vfx-shot-on-footage).
---

# Game VFX and particle effect

Use it when the deliverable is an effect a game engine plays: small, short, readable at speed, and either looping or one-shot. A physical study with measured numbers goes to `render-box-simulation-study`; tiles, characters and interface art to `render-box-2d-sprite-tileset-and-ui-kit`; an effect composited on filmed footage to `render-box-vfx-shot-on-footage`.

## What done looks like

- A flipbook: one PNG sheet of equal cells (8x8 at 128 px by default), frames in reading order, with a JSON beside it giving columns, rows, frame count, frames a second and whether it loops.
- The same frames as a numbered PNG sequence, and a preview loop played over a dark, a mid and a light ground.
- For a loop: the last frame flows into the first, measured, not judged by eye. For a one-shot: the first and last frames are empty.
- The silhouette reads at the size it will be played, and the effect's energy has three beats: anticipation, burst, dissipation.

## Define the look first

1. **`brief.md`:** the event (hit, fire, magic, smoke, trail), loop or one-shot, length in frames, the size it is played at in the game, and the engine that will play it.
2. **`look.json`:** the style, 3 to 5 colours from hot core to cool edge, the shape language (round, sharp, wispy), additive or alpha blending.
3. **`timing.json`:** frame count and rate (12 to 30 frames a second), and the frame of each beat.
4. **From the person:** the game's palette and an existing effect to sit beside, if there is one.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Shader and generative, a looping fire: goal: a 32-frame fire loop at 128 px for a top-down game · look: 4 colours from white core to deep red, upward teardrop shapes, additive blending · fixed: the frame count, cell size and the game's palette · checks: seam difference no larger than the largest frame-to-frame difference; cell edges empty; then seen: reads at 64 px over dark and light · judge at: frames 1, 8, 16, 24 and 32 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-game-vfx-and-particle-effect`; the style file, here `docs/styles/shader-and-generative.md`; `render-box-glsl` (for `glsl.render`); `render-box-vision-measure` (for `measure.visual`); `render-box-image-convert-vector` (for `image.sheet`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with game vfx and particle effect"}`; `docs_list {q: "what number passes for game vfx and particle effect"}`; `docs_list {q: "what should I do first on game vfx and particle effect"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/effect.frag` · `src/timing.json` · `src/pack_flipbook.py` · `assets/palette.png`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `glsl.render` of `src/effect.frag` with seconds, width, height and fps as saved in the recipe; it writes one video of the loop. Use a small square frame while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 8, 16, 24 and 32: `measure.visual` of frame 32 against frame 1 shows no more change than any neighbouring pair; the cell border is empty on every frame; all five on one `image.sheet` over dark and light. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change. `sprite.flipbook` packs the frames into the sheet and measures cell bleed and the loop's seam (or a one-shot's empty ends) in one call.
**Ladder.** 1 grey blobs with the final timing and beats, check: the three beats land on their frames · 2 final shape and palette on one frame (lookup), check: silhouette reads at play size; colours from the palette only · 3 full motion and the loop seam, check: seam change no larger than a neighbouring pair · 4 secondary layers: sparks, smoke, glow (lookup), check: the main shape still reads first · 5 flipbook pack and frame data, check: cell count and frame data agree; borders empty. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: engine particles with budgets. Not for a generator: a generated flipbook texture may be a source.

## Steps

1. **Pick the route by look.** A fragment shader for fire, energy, magic and stylised smoke (`glsl.render`); a Blender script for volumetric smoke, debris and lit 3D effects (`blender.preview`, then `blender.render`); a seeded canvas page for drawn and pixel effects (`web.capture`). Fluid splashes to choose between can come from `particles.batch`, which needs a GPU machine. Breaking props and debris that the engine plays as meshes, not sprites: the `h_style_rbd_nodes` Blender extension fractures and bakes the prop and writes a vertex-animation texture with its JSON (`hrbd.export_vat(filepath="out/debris.json", basis="UNITY")`, or `"BLENDER"` axes for other engines) or FBX bones; a flipbook of the same bake covers the distant view.
2. **Make time a loop.** Every moving term uses a period that divides the loop length, so the last frame meets the first by construction. A one-shot starts and ends empty.
3. **Block the beats** in grey first: anticipation (1 to 3 frames), burst, dissipation (the longest part).
4. **Render small and square**, on black for additive effects or with a matte for alpha ones.
5. **Split frames** with `video.frames`, then pack the sheet and write its JSON with a short Pillow script in `sandbox.run`.
6. **Measure the seam** with `measure.visual` (last frame against first, compared with a neighbouring pair) and check that each cell's border pixels are empty so cells do not bleed.
7. **Preview** the packed sheet played in a page over three grounds (`web.capture`) and make the judging `image.sheet`.

A worked source-only world for the smallest version is in `examples/common/grid/game-vfx-and-particle-effect/` (written from reading, not run).

## Add complexity in this order

1. One shape with final timing.
2. Colour ramp from core to edge.
3. Loop seam or clean start and end.
4. Secondary elements: sparks, embers, smoke.
5. Distortion or glow layers as separate sheets.
6. Variants: three seeds of the same effect so repeats do not look stamped.

## Sub-kinds

- **Hit and impact:** one-shot, 8 to 16 frames, biggest on frame 2 or 3.
- **Fire, smoke and aura loops:** 16 to 64 frames, seam measured.
- **Magic and energy:** shader route; a clear direction of travel.
- **Explosion:** one-shot with a long smoke tail; flash, fireball, smoke as layers.
- **Trail and projectile:** a tileable strip, not a grid.
- **Pixel-art effect:** drawn at final size, 4 to 8 colours, no smoothing, 8 to 12 frames a second.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | Chunky smoke and bursts with ramp colours, the common look for 3D games. | nothing |
| Toon and cel (`toon-and-cel`) | core | Flat shapes with hard edges and two or three tones; smears on the burst. | nothing |
| Anime (`anime`) | core | Sharp impact frames, speed lines and held flashes. | nothing |
| Pixel art (`pixel-art`) | core | Drawn at final size with 4 to 8 colours and no smoothing; 8 to 12 frames a second. | nothing |
| Shader and generative (`shader-and-generative`) | core | Fire, energy and magic as a fragment shader whose periods divide the loop. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Volumetric smoke and fire from Blender; slow, so render small. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted debris and voxel puffs; low frame counts. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Painted wisps and soft ramps. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Boiling line effects drawn on twos. | nothing |
| Flat vector (`flat-vector`) | works | Shape bursts and rings for interface and casual games. | nothing |
| Motion graphics (`motion-graphics`) | works | Shape-layer bursts and accents. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Soft-body and particle bursts as showpieces. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Liquid splashes and bubbles; refraction is slow. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | 1-bit smoke and dithered flashes. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Glitch bursts and scan effects. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two-tone smoke and flashes. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Shields, muzzle flashes, engine glows and holograms. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Neon bursts and 16-bit style explosions. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | Rare for this project type; no worked example was found. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Rare for this project type; no worked example was found. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Rare for this project type; no worked example was found. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Rare for this project type; no worked example was found. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. | nothing |
| Kinetic typography (`kinetic-typography`) | rare | Rare for this project type; no worked example was found. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Rare for this project type; no worked example was found. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare for this project type; no worked example was found. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. | nothing |

## Sound

None in the deliverable. If asked, one short event sound per effect, peak on the burst frame.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Loop seam | `measure.visual`, last frame against first | no more change than a neighbouring pair |
| Cell bleed | border pixels of every cell | empty |
| One-shot ends | first and last frame | empty |
| Sheet size | the packed PNG | a power of two on each side, 2048 at most by default |

## Not available yet

- An export check for engine particle files (Godot scenes, Effekseer files): today the deliverable is the flipbook and its JSON, which every engine reads.
- Motion-vector sheets for frame blending.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, `src/effect.py` and `look.md` · check: the target is written first, for example a 16-frame hit spark on a 4 by 4 sheet that loops clean; `world_files` lists every path the recipe names · search: "game effect", "game vfx"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: palette, shape and timing in `look.md` · search: "define the look", "effect timing"
3. **Make the effect** · ops `glsl.render`, `blender.preview` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the effect reads at game size · search: "particle effect", "shader"
4. **Flipbook** · ops `sprite.flipbook`, `video.frames` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the sheet loops with no pop · search: "flipbook", "sprite sheet"
5. **Lay out the parts on trunk** · ops `sprite.flipbook` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `sprite.flipbook`, `video.frames` · world `world_branch {world_id, name}` per part: `core`, `sparks`, `smoke` · check: `core` writes `src/parts/core.py` (the main burst); `sparks` writes `src/parts/sparks.py` (sparks and debris); `smoke` writes `src/parts/smoke.py` (smoke and glow); each passes its own check alone · search: "hit spark", "explosion"
7. **Assemble by merge** · ops `sprite.flipbook` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge layers"
8. **Branch and compare** · ops `sprite.flipbook`, `video.frames` · world `world_branch {world_id, name}` per alternative (two timings), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "timing"
9. **Verify** · ops `measure.visual`, `image.sheet` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `sprite.flipbook` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "game effect delivery", "flipbook"
### Assemble by merge
Merge core, then sparks, then smoke: layers in draw order. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: timing is trunk's; a colour both changed is the look's: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two timings) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
## Particles in a page (three.quarks)

For a burst, trail, aura or mesh-particle effect built in a three.js page (captured with `web.capture`, or played in an
interactive piece), use the image's three.quarks 0.16 (MIT) instead of writing a particle system: map
`{"imports": {"three": "./vendor/spark/three.module.min.js", "quarks.core": "./vendor/quarks/quarks.core.esm.js",
"three.quarks": "./vendor/quarks/three.quarks.esm.js"}}`, make a `BatchedRenderer`, add each `ParticleSystem`'s
emitter to the scene, and call `batch.update(dt)` with a fixed step from the seek time, never the wall clock. Seed it:
replace `Math.random` with a seeded generator before the systems are built, so a seek renders the same frame. Check:
two captures with the same seed give identical frames, a different seed differs, and the flipbook's last frame of a
loop matches the first (`measure.motion`). Pitfalls: `update` with the frame's real delta drifts between captures; an
emitter left `looping` in a one-shot keeps spawning past the end; additive blending on a light ground vanishes.
Best for a stylised game burst or trail a game will also play from the same page. Not for smoke, fire or liquid that
must move like a fluid: use Blender's Mantaflow (`blender.render`) or `glsl.render`.
