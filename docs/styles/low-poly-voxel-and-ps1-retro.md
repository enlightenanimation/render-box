---
name: low-poly-voxel-and-ps1-retro
title: Low poly, voxel and PS1 retro
description: 3D that shows its building blocks: a few flat polygons, cubes on a grid, or the rendering faults of 1990s consoles.
aliases: low poly, lowpoly, voxel art, voxels, ps1 style, psx graphics, playstation 1 look, n64 style, retro 3d, blocky 3d, flat shaded polygons, sprite stacking, faceted 3d, 低多边形, 体素风格, cubes, cube world, made of cubes, blocky shapes, few polygons, low polygon, old playstation, playstation, ps1 game
not: Drawn pixels on a 2D grid belong to Pixel art; smooth simplified shapes belong to Stylized 3D.
---

# Low poly, voxel and PS1 retro

3D that shows its building blocks: few flat polygons, cubes on a grid, or the rendering faults of 1990s consoles. The limits are the style.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Clean flat-shaded low poly.** 200 to 2,000 triangles per prop, flat shading, vertex or palette-texture colour, soft sun with full shadows, no pixelation. Also called low poly island, faceted, flat shaded. Differs by: 200 to 2,000 triangles per prop; `bpy.ops.object.shade_flat()`; Colour from vertex colours or a small palette texture; Soft sun (angle 5 to 10 degrees) plus sky; full-resolution output; No pixelation, no wobble. Route: Cycles (works today): `blender.render` at 64 samples; EEVEE (GPU machines, being built): a good fit: ray tracing off or screen, 16 to 32 samples. Tell it apart by: Every face is one flat tone; Edges are crisp at full resolution (no nearest-neighbour steps); Triangle count per prop under 2,000.
- **Low poly with pixel textures.** Characters of 300 to 1,500 triangles with hand-pixelled 64 to 256 px textures on Closest, unlit or one-step shading, modern resolution output. Also called pixel texture low poly, handheld-console style, low poly character. Differs by: Characters 300 to 1,500 triangles; Hand-pixelled textures 64 to 256 px, Closest interpolation; Unlit or one-step shading; modern output resolution (no downscale). Route: Cycles (works today): `blender.render` with emission materials, 16 samples; EEVEE (GPU machines, being built): unlit materials, 8 samples. Tell it apart by: Texels square and sharp at full resolution; Silhouette shows the low polygon count; No smooth lighting gradients.
- **N64-style soft low poly.** Blurry bilinear 32 to 64 px textures instead of crisp pixels, vertex colours for shading, distance fog, slightly higher polygon count than PS1, no wobble. Also called n64 graphics, bilinear low poly. Differs by: Textures 32 to 64 px with Linear interpolation (blurry); Vertex colours carry the shading; Distance fog from a Mist pass, starting at 10 to 20 m; No vertex wobble; 320 by 240 render with soft upscale (`flags=bilinear`). Route: Cycles (works today): `blender.render` then `ffmpeg.run`; EEVEE (GPU machines, being built): works; unlit vertex-colour materials. Tell it apart by: Textures are smooth blurs, not squares; Fog hides the far clip; No vertex jitter.
- **PS1 retro.** 320 by 240 render, textures 64 to 128 px on Closest, vertex snapping, no perspective-correct textures in the page route, vertex lighting, 15 fps option. Also called psx graphics, ps1 horror, retro 3d. Differs by: Render 320 by 240, upscale with `scale=.:flags=neighbor`; Textures 64 to 128 px, interpolation Closest; Geometry Nodes camera-space vertex snap (see the column sheet); Vertex lighting or unlit; optional 15 fps; dither with `paletteuse=dither=bayer`. Route: Cycles (works today): `blender.render` at 4 to 16 samples with `filter_width` 0.01, then `ffmpeg.run`; EEVEE (GPU machines, being built): the natural engine: unlit, 8 samples, `filter_size` 0.01. Tell it apart by: Vertices jump in whole steps as the camera moves; Texels are visible squares; Output is an integer multiple of 320 by 240.
- **Sprite stacking.** Model sliced into 12 to 32 horizontal pixel layers drawn with a one-pixel vertical offset, rotated in 16 or 32 steps. Also called stacked sprites, fake 3d pixel, slice stack. Differs by: Slice the model into 12 to 32 horizontal layers (Boolean with thin slabs, or orthographic top renders with clipping); Each slice a small pixel image, 16 to 64 px; Draw slices with a one-pixel vertical offset; rotate in 16 or 32 steps. Route: Cycles (works today): `blender.render` (top-down orthographic, clip start and end stepped) then `sandbox.run` to pack; EEVEE (GPU machines, being built): speeds the many small renders. Tell it apart by: Slice count equals the stated number; Rotation steps are even; Each slice has clean pixel edges.
- **Voxel art.** Everything on a cube grid of 16 to 128 cells, one colour per voxel from a 16 to 64 colour palette, soft global light. Also called magicavoxel, voxel model, cube world. Differs by: Grid 16 to 128 cells a side; every element aligned; One colour per voxel from a 16 to 64 colour palette; Remesh modifier in `BLOCKS` mode turns any mesh into cubes (`octree_depth` 4 to 7); Soft sky light, sharp sun. Route: Cycles (works today): `blender.render` at 64 samples; EEVEE (GPU machines, being built): fine; soft shadows by jitter. Tell it apart by: All edges lie on the grid; Colour count at or under the palette size; No bevels or smooth shading.

## What makes it read

1. Triangle budget: 50 to 500 per prop, 300 to 1,500 per character, visible in the silhouette.
2. Shading is flat per face for low poly and voxel (no smooth normals).
3. Textures, where used, are 64 to 256 px with nearest-neighbour filtering (Closest), 8 to 16 colours each.
4. PS1 only: the frame is rendered at 320 by 240 and scaled up without smoothing; colour is 15-bit with ordered dither; vertices snap to a coarse grid so they jitter in motion; fog hides the distance.
5. Voxel only: one cube size for the whole scene; nothing rotates off the grid except the camera.
6. No bevels, no subdivision, no depth of field blur on retro variants.
7. Palette is limited and bright: 8 to 32 colours for a whole scene.

## Define the look first

- Which sub-look. Default: clean low poly.
- Triangle and texture budget per asset class. Default: 300 triangles per prop, 128 px textures.
- Palette: a named list of colours. Default: 16 colours.
- Output resolution and scale factor. Default for PS1: 320 by 240 scaled 4 times to 1280 by 960, then padded to the delivery frame.
- Light: baked-looking vertex light, or soft modern light. Default: soft sun plus sky for clean low poly, unlit textures for PS1.
- Frame rate. Default: 24 fps for clean low poly, 12 to 15 fps animation for PS1.

## Build it

### Cycles route

Cycles only. The retro variants avoid light transport noise by using emission, so they render fast.

Clean low poly:
1. Model with low counts; apply a Decimate modifier (Collapse, ratio 0.1 to 0.3) to generated meshes. Shade flat (`bpy.ops.object.shade_flat()` in object mode, or set `polygon.use_smooth = False` on every face), and add no Smooth by Angle modifier.
2. Materials: Principled BSDF, roughness 0.8 to 1.0, one flat colour per face group, or a 16 by 16 palette texture with UVs collapsed onto swatches.
3. Light: sun strength 3, angle 5 degrees; sky colour fill at 0.7. 64 samples, denoise on.

PS1 retro:
1. Textures: reduce to 120 to 240 px on the long side and 8 to 16 colours with `image.edit` or `image.pixel_clean`. Set every Image Texture node to Closest interpolation (Linear for the N64 variant).
2. Shading: plug textures into an Emission shader (unlit), or multiply by a vertex colour attribute for painted light. World strength 0.
3. Vertex wobble: a Geometry Nodes modifier, last in the stack, that moves each position into camera space (Active Camera node into Object Info, its Transform output through Invert Matrix into a Transform Point node; the Camera Info node gives only the projection matrix), snaps it (Vector Math node set to Snap, increment about 1/160 of the view width at that depth, or a fixed 0.01 to 0.03 units), and moves it back.
4. Fog: enable the Mist pass (start 5, depth 20 to 40) and mix the fog colour over the frame in the compositor.
5. Render at `resolution_x: 320, resolution_y: 240`, samples 1 to 4, pixel filter width 0.01 (`scene.cycles.filter_width = 0.01`), Standard view transform.
6. Finish with `ffmpeg.run`: reduce colour with ordered dither (`palettegen` then `paletteuse=dither=bayer`, 256 colours standing in for 15-bit), then scale with `scale=...:flags=neighbor` to the delivery size. `ffmpeg.run` takes raw arguments behind an allowlist, so confirm these filters are admitted on the first call.

Voxel:
1. Build from a 3D array in the script: one cube instance per filled cell through Geometry Nodes (Mesh to Points plus Instance on Points) or remesh a model with a Remesh modifier in Blocks mode, octree depth 4 to 6.
2. Flat colour per voxel from a palette attribute; soft sun and ambient occlusion-like sky fill.

Sprite stack: draw or render top-down slices of the object at 16 to 64 px, then draw them one pixel apart upward, rotating each slice by the view angle; nearest filtering throughout. This is a 2D compositing step done in `sandbox.run` or a canvas page.

### EEVEE route (GPU machines, being built)

The natural engine for this look: unlit or vertex-lit materials need no ray tracing (`use_raytracing = False`), 8 to 16 `taa_render_samples`, and hard shadows or none (`scene.eevee.use_shadows = False`). Keep textures on Closest and `scene.render.filter_size` at 0.01 for crisp pixels (EEVEE reads the render filter size, Cycles its own `filter_width`). The Geometry Nodes vertex snap is engine-independent. Affine texture warping is still not available in either engine. Set `scene.render.engine = "BLENDER_EEVEE"` (the only EEVEE name in 5.3; `BLENDER_EEVEE_NEXT` is gone). Quality is `scene.eevee.taa_render_samples` (16 to 64). There is no Bloom setting (`use_bloom` does not exist): use the compositor Glare node with Type set to Bloom. Ambient occlusion and screen-space reflection switches are gone too; `scene.eevee.use_raytracing` with `ray_tracing_method` `SCREEN` or `PROBE` replaces them. Shadows are per light (`light.use_shadow`, `use_shadow_jitter`, `shadow_jitter_overblur`) and per object (`visible_shadow`), with `scene.eevee.use_shadows`, `shadow_ray_count` and `shadow_step_count` for the scene. Materials choose `surface_render_method` `DITHERED` or `BLENDED`, and `use_backface_culling`. The Cycles route above stays the one that works today and on CPU machines. Names confirmed in `rna_scene.cc`, `rna_material.cc` and `rna_light.cc` of the 5.3 release source; not rendered.

### In a page or shader

`web.capture` with three.js: `flatShading: true`, `NearestFilter` textures, a low-resolution render target scaled up with nearest filtering, and a post pass for dither. Vertex snapping and affine texture warping are easy in a custom vertex shader, which makes the page route the more faithful PS1 route. `glsl.render` for dither and colour-depth passes.

### On footage

Not applicable, apart from down-resolution and dither as an effect (see the Dither, halftone, ASCII and 1-bit style).

### Grade and finish

- **View transform:** Standard. No tone mapping: old consoles output plain display colour.
- **Contrast:** High and simple. Vertex-lit or flat-lit faces; no soft falloff. Black can be full 0.
- **Palette and saturation:** Quantise to 15-bit colour (32 levels a channel) with ordered dither for the PS1 look; 16 to 32 colours for strict retro. Saturation 0.5 to 0.7.
- **Texture and order:** Render at 320×240 (or 480×270) and scale up by whole numbers with nearest neighbour. Affine texture wobble and vertex snapping are scene effects, not grade. Optional light scanlines; no bloom, no film grain.
- **Measure:** Levels per channel after quantising; no in-between pixels after scaling (unique colours unchanged); output size an exact multiple.
- **Apply with:** `blender.render` at low resolution, `sandbox.run` (FFmpeg `scale=flags=neighbor`, dither script), `image.pixel_clean`, `glsl.render`.

### Sound

- **Palette:** Mid-1990s console sound: sampled instruments at low sample rates (11 to 22 kHz), short loops, General MIDI style patches, tracker-module drums, thin reverb. For voxel and block worlds, soft marimba, music box and gentle piano instead. Effects are short samples with audible grit.
- **Tempo and rhythm:** 90 to 140 bpm. Music loops every 8 or 16 bars with an obvious loop point; that is part of the look.
- **Mix and effects:** Resample music and effects down to 22 kHz (or 11 kHz) and back up, 12-bit crush for grit, low-pass at 8 to 10 kHz. Narrow stereo. A short cheap reverb (decay under 1 s). -16 LUFS; do not over-compress.
- **Made with:** `music.midi` + `music.render` (FluidSynth General MIDI soundfont is right for this), `sound.resample`, `ffmpeg.run` (`lowpass`, `aresample`), a bit-crush step in `sandbox.run` (numpy), `mix.build`. Library: Sonic Pi samples.

### Operations and skills used today

`blender.render`, `blender.check`, `image.pixel_clean`, `image.edit`, `image.sheet`, `ffmpeg.run`, `web.capture`, `glsl.render`, `model.preview`; the index already holds methods for PS1 rendering, per-platform budgets and sprite stacks.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One faceted tree and rock on a flat ground with hard pixels, one still.",
  "style": "Low poly, voxel and PS1 retro",
  "checks": [
    "every face is one flat tone",
    "edges are hard, with no soft pixels",
    "eight or fewer colours cover 95 percent of the frame"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 1,
    "samples": 8
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then adds a cone-stack tree and an icosphere rock with flat shading and one flat colour a face group, no textures, a sun with a hard shadow, the Standard view transform and film filter size 0, and renders small for nearest-neighbour enlargement later.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** count colours in `sandbox.run`; enlarge with nearest neighbour and look for soft edges on an `image.sheet`.

## Motion

Clean low poly: 24 fps, smooth or lightly stepped. PS1: animate at 12 to 15 fps with linear interpolation and no easing on mechanical moves; camera on a fixed rail or tank-style turns. Voxel and sprite stack: rotation in fixed steps (for example 16 or 32 directions) reads better than free rotation.

## Production

This style follows the `game-cinematics` production pipeline (lead skill `render-box-game-trailer-and-store-capsule`). The stages below change in this style; the rest run as that pipeline says: `voice`, `sequence`, `edit`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `plan` | Keep polygon counts low and textures at most 256 by 256 (128 is typical), painting light and detail into them. | as the base stage | `blender.check`: closed meshes, applied scale and no missing textures |
| `previs` | the camera or layout test decodes at the declared width, height and fps | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `performance` | Animate with fixed-vertex skinning and a low stepped rate rather than smooth weight blending. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `light-masters` | Light: baked-looking vertex light, or soft modern light. Default: soft sun plus sky for clean low poly, unlit textures for PS1. | `blender.render` | `measure.grade`: Levels per channel after quantising; no in-between pixels after scaling (unique colours unchanged); output ... |
| `render` | Snap vertex positions to pixel positions of the output resolution and turn off all anti-aliasing. | `blender.preview`, `measure.layout`, `blender.render`, `glsl.render` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `mix` | Tempo and rhythm: 90 to 140 bpm. Music loops every 8 or 16 bars with an obvious loop point; that is part of the look. | `music.midi`, `music.render`, `sound.resample`, `ffmpeg.run` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Use palette textures (4 or 8 bit) and the console's ordered dither offsets when reducing colour. | `media.verify`, `measure.visual`, `blender.render`, `sandbox.run` | `media.verify`: upscale is an exact integer multiple (`media.verify`) |

## Loop

**Look brief.** Low poly, voxel and PS1 retro adds these lines to `src/look.md`, each with a value: which sub-look. default, palette, light, frame rate. default. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes low poly, voxel and ps1 retro look right"}`; `docs_list {q: "what goes wrong with low poly, voxel and ps1 retro"}`; `docs_list {q: "how do I check low poly, voxel and ps1 retro is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `blender.check` gives vertex and face counts: compare with the budget; Count unique colours in the frame in `sandbox.run`; PS1 output should fall under about 256 after dither; Zoom a frame 4 times: every texel and pixel edge must be hard. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: `blender.check` gives vertex and face counts: compare with the budget · 2 the full palette, line and light on that still, check: count unique colours in the frame in `sandbox.run`; PS1 output should fall under about 256 after dither · 3 motion at the look's own cadence (lookup), check: zoom a frame 4 times: every texel and pixel edge must be hard · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `blender.check` gives vertex and face counts: compare with the budget.
- Count unique colours in the frame in `sandbox.run`; PS1 output should fall under about 256 after dither.
- Zoom a frame 4 times: every texel and pixel edge must be hard.
- Failure 1, blurry textures: interpolation left on Linear or upscaling used bilinear. Fix both to nearest.
- Failure 2, looks like an unfinished modern model: smooth shading or soft shadows left on. Fix by shading flat and using unlit materials for PS1.
- Failure 3, vertex wobble swims on still objects: snapping in world space while the camera moves. Fix by snapping in camera space only.

## Not available yet

Blender extensions found on extensions.blender.org for this look, none in the worker image and none tried in background mode (GPL-3.0-or-later unless said, so usable only as extensions inside Blender): `voxel_lite` (model, paint and animate voxels), `blender_magicavoxel` (imports `.vox`; GPL plus MIT), `low_poly_colorizer` (face-material palette painting), `generate_tree_plugin` (low-poly trees), `wfc_3d_generator` (wave function collapse from tiles), `sprite_sheet_generator` (sprite sheets from animation).

- sprite-stacking skill: the slicing script for four-view sprite stacks.
- LODGen: triangle reduction to named budgets.
- Sprite Sheet Maker and blender-sprite-render: 3D to pixel sheets with optional pixelation.
- Low-poly tree generators and Building Tools: fast low-count props.
- CurioMesh: clean low-count quads from dense generated meshes.
- For the Clean flat-shaded low poly sub-look: today: `blender.render`.
- For the Low poly with pixel textures sub-look: today: `blender.render`.
- For the N64-style soft low poly sub-look: today: `blender.render` > `ffmpeg.run`.
- For the PS1 retro sub-look: today: `blender.render` > `ffmpeg.run`.
- For the Sprite stacking sub-look: blender-sprite-render (to add); today: `blender.render` > `sandbox.run` (slice and pack).
- For the Voxel art sub-look: MagicaVoxel VOX format importer (to add); today: `blender.render`.
- For the grade: lutgen-rs for palette LUTs; pillow-lut-tools.

Not verified for this page:

- Affine texture warping cannot be reproduced in Cycles, which always corrects perspective; only the page route can show it. The camera-space snapping node tree was not built or rendered here. PS1 texture and colour numbers come from another thread's tutorial record.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read for this style; values are the known console formats. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills: lowpoly-style, psx-horror-style, voxel-style, visual-console-eras (MIT).**
- **What they teach**
- **Triangle budgets to assert**: character 500 to 3000, prop 50 to 500, environment module 100 to 800, tree 200 to 800, vehicle 2000 to 8000; PS1 horror props 100 to 800. Textures 256 to 512 px for most assets, 64 to 256 for PS1, 1024 only for a hero; nearest filtering; flat shading or very low smoothing; no subdivision surface.
- **PS1 cues in order of weight**: few triangles with strong shapes, crunchy low-resolution texture, optional vertex wobble and affine warp, fog and darkness hiding the draw distance, analogue grit (CRT or tape) added sparingly in the grade.
- **Voxel rules**: one explicit voxel size for the whole piece (for example 0.1 m or 1 m); only cubes and stepped forms, no diagonal bevels; silhouette by steps; a small palette atlas; emission for glow blocks used rarely; remesh to blocks only when converting from a smooth mesh; pieces sized to chunk or tile multiples.

**From https://www.youtube.com/watch?v=390peMdni7s (cited; nothing copied).**
- **What it teaches**: PS1 look in Blender, with its values. SunnyIsOnline, 385k views.
  - Textures: scale down to 120 to 240 px; reduce to 8 colours (16 for a colourful object) with dithering; closest-pixel sampling (linear sampling is the blurrier N64 look).
  - Light is faked: a colour attribute painted on the vertices and multiplied with the texture, as games of the time did.
  - Vertex wobble: positions snapped to a coarse grid that follows the camera (the video uses an add-on with a grid of about 200 divisions on a Damped Track to the camera). Ours: snap projected positions to a 320 x 240 grid in a script or a node group.
  - Render: view transform Standard; film filter size 0 so edges stay hard; 12 frames a second for style, 24 to 30 for accuracy.
  - Resolution: render at a quarter size, or keep 1080p with three compositor nodes: Scale 0.25, Pixelate, Scale 4.
- **Operations**: `blender.render`, `sandbox.run` (colour reduction and dithering of textures).
- **Agent loop**: define the look (texture size, colour count, frame rate), write source, judge (unique colours a texture at most 16; no soft edge pixels).
- **Does not transfer**: the snapping add-on; its name and licence were not checked.

## Sources

- https://www.youtube.com/watch?v=5ycmDpYen-4 (PS1 graphics in Blender, search hit, not read)
- https://github.com/danielwh2/sprite-stacking (README read)
- https://www.reddit.com/r/blender/comments/1rylkw1/
- Clean flat-shaded low poly: https://www.youtube.com/watch?v=y7PdiGXbrD0
- Clean flat-shaded low poly: https://www.youtube.com/watch?v=0lj643VmTsg
- Low poly with pixel textures: https://www.youtube.com/watch?v=-XYryP_GU8o
- Low poly with pixel textures: https://www.youtube.com/watch?v=qO3D7LuV3Ys
- N64-style soft low poly: https://www.youtube.com/watch?v=7s7uSx18DUc
- N64-style soft low poly: https://www.youtube.com/watch?v=vubxL52NlAY
- PS1 retro: https://www.youtube.com/watch?v=vubxL52NlAY
- PS1 retro: https://www.youtube.com/watch?v=5ycmDpYen-4
- Sprite stacking: https://www.youtube.com/watch?v=xd0SUTWx8AE
- Sprite stacking: https://www.youtube.com/watch?v=N75-72giCPo
- Voxel art: https://www.youtube.com/watch?v=uKOBIHSgIwI
- Grade: https://www.reddit.com/comments/1q76ddr
- Sound: https://en.wikipedia.org/wiki/Module_file
- **Practice restated from** https://github.com/arjun988/blender-skills (MIT)
- **Practice restated from** https://www.youtube.com/watch?v=390peMdni7s (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Low poly, voxel and PS1 retro", "low poly", "world.render.json"
2. **Fix the look** (write which sub-look, palette, light, frame rate to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: `blender.check` gives vertex and face counts: compare with the budget · search: "lowpoly", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "PS1 retro", "Voxel art"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/terrain.py`, `src/pieces/props.py`, `src/pieces/character.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build terrain** on its own branch (`src/pieces/terrain.py`: ground and large forms; rendered alone with the trunk's op and params) · ops `blender.preview`, `model.preview` · world `world_branch`, `world_change` · check: Count unique colours in the frame in `sandbox.run`; PS1 output should fall under about 256 after dither · search: "low poly terrain"
6. **Build props** on its own branch (`src/pieces/props.py`: props and buildings; rendered alone with the trunk's op and params) · ops `blender.preview`, `model.preview` · world `world_branch`, `world_change` · check: Count unique colours in the frame in `sandbox.run`; PS1 output should fall under about 256 after dither · search: "low poly props"
7. **Build character** on its own branch (`src/pieces/character.py`: the character; rendered alone with the trunk's op and params) · ops `blender.preview`, `model.preview` · world `world_branch`, `world_change` · check: Count unique colours in the frame in `sandbox.run`; PS1 output should fall under about 256 after dither · search: "low poly character"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `image.pixel_clean` · world `world_change` · check: every item under Checks, legible text included · search: "Low poly, voxel and PS1 retro grade", "Low poly, voxel and PS1 retro sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`terrain` builds `src/pieces/terrain.py`; `props` builds `src/pieces/props.py`; `character` builds `src/pieces/character.py` · merge order: terrain, then props, then character; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: polygon budget, texture size and vertex snap are trunk's `src/look.md`; the `.blend` is rebuilt (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the PS1 retro sub-look's values into `src/look.md`, take-b the Voxel art values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
