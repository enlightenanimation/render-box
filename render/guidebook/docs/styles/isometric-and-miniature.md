---
name: isometric-and-miniature
title: Isometric and miniature
description: A small, complete world seen from above at a fixed angle, either with no perspective (isometric) or photographed as if it were a tiny physical model.
aliases: isometric room, isometric illustration, diorama look, tilt shift, tilt-shift miniature, tiny world, cutaway room, floating island, orthographic view, miniature model look, 等距视角, 微缩景观, tiny models, miniature models, model village, tilted view, tilted map, toy-like map, little blocks
not: Isometric tiles drawn pixel by pixel belong to Pixel art; a full-size room with a walking camera belongs to Photoreal 3D.
---

# Isometric and miniature

A small, complete world seen from above at a fixed angle, either with no perspective at all (isometric) or photographed as if it were a tiny physical model (miniature). The whole scene fits on a block the viewer could pick up.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Exploded and cutaway view.** Parts move apart along one axis by 0.5 to 1.5 part lengths with eased timing, cut faces capped in one flat colour, orthographic or 85 mm camera. Also called exploded view, cutaway, assembly animation. Differs by: Parts translate along one axis by 0.5 to 1.5 part lengths, eased, staggered 3 to 6 frames; Cut faces capped with one flat emission colour; Orthographic or 85 mm camera; thin leader lines optional. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): fine for the animation. Tell it apart by: Parts never intersect during the move; Cut faces are one flat colour; Order of separation follows the assembly order.
- **Floating island diorama.** Scene on a cut block of ground with visible layered sides, hung in an empty gradient background, small props and one focal object. Also called diorama cube, floating island, terrarium scene. Differs by: Ground cut to a block or disc with layered sides (soil, rock); Empty gradient background; One focal object 25 to 40 % of frame; props small; Slow 360 degree orbit or bobbing loop. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): fine. Tell it apart by: The base has visible cut sides; Background has no horizon; Loop closes (first frame equals last plus one).
- **Isometric game tiles.** Camera X rotation 60 degrees for 2 to 1 pixel lines, fixed pixels per unit, tiles on a grid with transparent ground, no depth of field. Also called iso tiles, 2 to 1 tiles, dimetric. Differs by: Camera X rotation 60 degrees, Z 45 degrees, orthographic; `ortho_scale` set so one grid unit is a fixed pixel count (for example 64 px); Transparent film; no depth of field; light fixed across all tiles. Route: Cycles (works today): `blender.render` whose script sets `film_transparent`, then `sandbox.run` to pack an atlas; EEVEE (GPU machines, being built): suits hundreds of tiles. Tell it apart by: Floor edges step exactly 2 pixels across per 1 down; Tile footprint width equals the stated pixel count; Alpha is clean (no fringe).
- **Isometric room.** Two walls and a floor only, orthographic camera at 54.7 and 45 degrees, bevelled furniture, one warm lamp plus soft sky. Also called isometric bedroom, cutaway room, room diorama. Differs by: Two walls and a floor; walls 0.1 to 0.2 m thick; Orthographic camera, rotation 54.736, 0, 45 degrees; Bevelled furniture; one warm lamp (emission plus point light) and soft sky. Route: Cycles (works today): `blender.render` at 128 samples; EEVEE (GPU machines, being built): jittered soft shadows, 32 samples. Tell it apart by: Vertical edges vertical; both floor axes at 30 degrees to horizontal; Room fills 70 to 85 % of the frame; One warm and one cool light source visible in the shading.
- **Isometric tech illustration.** Flat or soft-gradient colours in a brand palette, no texture, floating platforms and devices, soft contact shadows, orthographic. Also called isometric illustration, saas isometric, isometric icon. Differs by: Flat or soft-gradient materials in a brand palette of 3 to 5 colours; No textures; floating platforms with rounded corners; Soft contact shadows only; orthographic camera. Route: Cycles (works today): `blender.render` with emission or diffuse-only materials; EEVEE (GPU machines, being built): 32 samples with jittered shadows. Tell it apart by: Colour count at or under 5 plus tints; No texture detail; Objects float with a soft shadow beneath.
- **Tilt-shift miniature.** High-angle perspective camera 30 to 45 degrees down, sharp band over the middle third, saturation plus 15 to 25 %, playback speeded 2 to 4 times. Also called miniature effect, fake miniature, tilt shift. Differs by: Perspective camera pitched 30 to 45 degrees down, lens 35 to 50 mm; Depth of field: f/1.2 to f/2.8 focused on the mid ground, or a masked blur in post; Saturation plus 15 to 25 %; Time-lapse feel: motion sped 2 to 4 times, 12 to 15 fps. Route: Cycles (works today): `blender.render` then `ffmpeg.run` (`eq=saturation=1.2`; blur by `gblur` under a gradient mask); EEVEE (GPU machines, being built): camera depth of field works. Tell it apart by: Sharp band covers about the middle third; Top and bottom thirds are visibly blurred; Mean saturation above the ungraded render.

## What makes it read

1. Camera angle is exact and never changes in a shot. True isometric: rotation X 54.736, Y 0, Z 45 degrees. Game 2:1: X 60, Z 45.
2. Orthographic projection for the isometric sub-looks: parallel lines stay parallel.
3. The scene is bounded: a base block with clean cut sides, 5 to 15 percent of the scene height thick, on a plain background.
4. Chunky scale: props 1.2 to 1.5 times real proportion, bevels large enough to see (2 to 5 percent of object size).
5. Soft top light with clear contact shadows; no harsh black shadows.
6. Miniature only: depth of field so shallow that only a band of 10 to 20 percent of the frame height is sharp; saturation raised 15 to 30 percent.
7. Everything snaps to a grid; rotations in 90 degree steps.

## Define the look first

- Sub-look. Default: diorama room, true isometric.
- Grid unit and block size. Default: 1 unit grid, block 8 by 8 units.
- Palette: background colour, 4 to 6 object hues. Default: pastel background, slightly more saturated objects.
- Light: one soft key direction. Default: from upper left front, shadows falling right.
- Background: plain colour or gradient. Default: plain, same hue as the block's shadow side.
- Motion: locked camera with small loops inside the scene, or a slow 90 degree turntable. Default: locked.

## Build it

### Cycles route

Cycles only; nothing here needs another engine.
1. Camera: `cam.data.type = 'ORTHO'`, rotation (54.736, 0, 45) degrees, `ortho_scale` equal to about 1.6 times the block width. Place it far enough back that nothing clips. Square or 4:5 output suits a single block.
2. Base: a cube scaled to the block, bevel 0.02 to 0.05, top material for ground and a darker side material. For a room, add two walls and a floor with thickness 0.1 to 0.2 units; leave the two camera-facing walls out.
3. Dress on the grid by script: furniture and props from the library or from generators, each snapped to grid cells and rotated in 90 degree steps.
4. Materials: Principled BSDF, roughness 0.7 to 0.9, flat colours from the palette. Use the Toon and cel style for a flat variant.
5. Light: one large area light above (size about the block width, 300 to 1,000 W by scene scale), a second behind as fill at one third strength, world a flat colour at 0.3 to 0.6. Set the ground plane under the block to the background colour and make it a shadow catcher, or simply large and the same colour.
6. Miniature sub-look: perspective camera, focal length 85 to 135 mm, pitched 30 to 45 degrees down from a distance. `dof.use_dof = True`, focus on the subject, f-stop 0.5 to 1.2 at real scale (a 100 m scene needs a very low f-stop to blur like a 1 m model). Standard or AgX with saturation 1.2 in the compositor.
7. `blender.preview` at 16 samples, then `blender.render` at 128 samples with denoise.

### EEVEE route (GPU machines, being built)

Good for long orthographic loops and tile sets, where hundreds of frames or sprites are needed. Orthographic camera settings are the same. Soft contact shadows: light `shadow_soft_size` 0.2 to 0.5, `use_shadow_jitter = True`, `shadow_jitter_overblur` 5 to 10, `taa_render_samples` 32 or more. Depth of field for the miniature look works in EEVEE with the same camera `dof` settings. Set `scene.render.engine = "BLENDER_EEVEE"` (the only EEVEE name in 5.3; `BLENDER_EEVEE_NEXT` is gone). Quality is `scene.eevee.taa_render_samples` (16 to 64). There is no Bloom setting (`use_bloom` does not exist): use the compositor Glare node with Type set to Bloom. Ambient occlusion and screen-space reflection switches are gone too; `scene.eevee.use_raytracing` with `ray_tracing_method` `SCREEN` or `PROBE` replaces them. Shadows are per light (`light.use_shadow`, `use_shadow_jitter`, `shadow_jitter_overblur`) and per object (`visible_shadow`), with `scene.eevee.use_shadows`, `shadow_ray_count` and `shadow_step_count` for the scene. Materials choose `surface_render_method` `DITHERED` or `BLENDED`, and `use_backface_culling`. The Cycles route above stays the one that works today and on CPU machines. Names confirmed in `rna_scene.cc`, `rna_material.cc` and `rna_light.cc` of the 5.3 release source; not rendered.

### In a page or shader

`web.capture` with three.js OrthographicCamera at the same angles, flat or toon materials, soft shadow map. For the explainer sub-look, CSS or SVG with an isometric transform (`rotateX(54.7deg) rotateZ(45deg)`, or SVG matrices) through `web.capture` or `svg.render` gives crisp vector output. A 2:1 tile is drawn as a diamond twice as wide as tall.

### On footage

Tilt-shift on real footage: `ffmpeg.run` with a blur masked by a vertical gradient (sharp band in the middle third), saturation up 20 to 30 percent, and optionally 12 fps frame dropping so movement looks like stop motion. `video.depth` gives a depth map for a more accurate blur.

### Notes that hold on every route

- Exact names: `camera.data.type = "ORTHO"`, `ortho_scale`, `dof.use_dof`, `dof.aperture_fstop`, `dof.focus_object`.
- For 2 to 1 game tiles the camera X rotation is 60 degrees, not 54.736.

### Grade and finish

- **View transform:** AgX for realistic miniatures; Khronos PBR Neutral or Standard for clean isometric illustration.
- **Contrast:** Soft and bright: large soft key (sun angle 5 to 15 degrees), strong ambient fill, blacks 0.06 to 0.10 so it reads as a small lit model.
- **Palette and saturation:** Pastel to candy: 4 to 6 hues, saturation 0.4 to 0.6, plain ground colour taken from the palette.
- **Texture and order:** Tilt-shift: blur rising toward top and bottom of frame (Defocus from the depth pass with a very wide aperture, or a gradient-masked blur of 1 to 2 % of height). Slight saturation lift of 5 to 10 %. No grain; soft contact shadows.
- **Measure:** Sharp band covers the subject (30 to 40 % of height); ground colour uniform within Delta E 3; no clipped whites on the pale ground.
- **Apply with:** `blender.render` (`passes: true` for depth, Defocus or Blur nodes), `sandbox.run` (FFmpeg `gblur` with a gradient mask).

### Sound

- **Palette:** Small things sound small: light clicks, taps, tiny bells, wooden knocks, soft pops as objects appear. Music is cosy: music box, celesta, ukulele, soft marimba, a felt piano, a warm pad. A quiet room or garden ambience, as heard from above and far away.
- **Tempo and rhythm:** 80 to 110 bpm, gentle swing. Objects pop in on beats or half beats, one sound each.
- **Mix and effects:** Raise the pitch of effects 3 to 7 semitones and shorten them so they read as miniature; cut lows below 150 Hz on effects. Little reverb, close and dry, like a tabletop. -16 LUFS, soft dynamics.
- **Made with:** `sound.design`, `sound.resample` (pitch up), `music.midi` + `music.render` (VCSL music box, celesta, marimba), `foley.events`, `mix.build`. Library: VCSL.

### Operations and skills used today

`blender.render`, `blender.preview`, `blender.check`, `web.capture`, `svg.render`, `ffmpeg.run`, `video.depth`, library models; skill `render-box-procedural`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A small room corner seen in true isometric view, one square still.",
  "style": "Isometric and miniature",
  "checks": [
    "vertical edges are vertical in the frame",
    "the three visible axes are 120 degrees apart",
    "the room fills the square with an even margin"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 1,
    "samples": 16
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then builds a floor and two walls from a cube with Solidify and Bevel modifiers, adds two bevelled props, a large soft area light above and a warm small one, and an orthographic camera turned 45 degrees about Z and tilted 54.736 degrees from vertical, with a square output.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `measure.layout` or a line fit in `sandbox.run` for the edge angles; `image.sheet` beside the reference.

## Motion

24 or 30 fps. The camera is locked; life comes from small loops in the scene (a door, smoke, a vehicle on a path, a light flicker) of 2 to 6 seconds. Turntables rotate the block, not the camera, in a slow eased 90 or 360 degree turn. Miniature footage looks best at 12 to 15 fps with no motion blur.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `edit`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Draw objects back to front so nearer ones cover farther ones. | `blender.preview` | `measure.grade`: Sharp band covers the subject (30 to 40 % of height); ground colour uniform within Delta E 3; no clipped ... |
| `assets` | Use 2:1 tiles (for example 128 by 64) and place them with screen x = (map x - map y) times half width, y = (map x + map y) times half height. | `kit.isometric`, `blender.render`, `measure.layout` | `measure.layout`: `measure.layout` finds tile origins on the isometric grid within 1 px |
| `layout` | For the miniature look, view from high up, blur the top and bottom bands, and run the video slightly fast to remove apparent inertia. | `measure.layout`, `blender.check` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Motion: locked camera with small loops inside the scene, or a slow 90 degree turntable. Default: locked. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `lighting` | Light: one soft key direction. Default: from upper left front, shadows falling right. | `blender.render`, `measure.visual`, `measure.grade` | `measure.visual`: `measure.visual` against the approved key frame stays within tolerance |
| `compositing` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `web.capture`, `ffmpeg.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `sound` | Tempo and rhythm: 80 to 110 bpm, gentle swing. Objects pop in on beats or half beats, one sound each. | `sound.design`, `sound.resample`, `music.midi`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: AgX for realistic miniatures; Khronos PBR Neutral or Standard for clean isometric illustration. | `media.verify`, `blender.render`, `sandbox.run` | `media.verify`: `media.verify` reports the declared size |

## Loop

**Look brief.** Isometric and miniature adds these lines to `src/look.md`, each with a value: sub-look. default, grid unit and block size. default, palette, light, background, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes isometric and miniature look right"}`; `docs_list {q: "what goes wrong with isometric and miniature"}`; `docs_list {q: "how do I check isometric and miniature is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Read back the camera with `blender.check`: orthographic type and the exact rotation; In a 2:1 dimetric frame, measure a floor tile: width over height must be 2.0 within 2 percent; Miniature: measure sharpness by rows; the sharp band should cover 10 to 20 percent of frame height. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: read back the camera with `blender.check`: orthographic type and the exact rotation · 2 the full palette, line and light on that still, check: in a 2:1 dimetric frame, measure a floor tile: width over height must be 2.0 within 2 percent · 3 motion at the look's own cadence (lookup), check: miniature: measure sharpness by rows; the sharp band should cover 10 to 20 percent of frame height · 4 texture, grade and finish (lookup), check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: words face the camera (not laid on the iso plane), or a plane turned at most 40 degrees.
- Signature: run `measure.grade` with `style: "isometric-and-miniature"` on each still; it checks four to six object hues (`hues.count` 3 to 12); a coloured set on a plain ground in the shadow side's hue (`hues.chroma_share` at least 40); shapes, not drawn lines (`lines.density` at most 1); clean rendered surfaces (`texture.grain` at most 0.4). A take that fails it does not read as this style, however its colours look.
- Read back the camera with `blender.check`: orthographic type and the exact rotation.
- In a 2:1 dimetric frame, measure a floor tile: width over height must be 2.0 within 2 percent.
- Miniature: measure sharpness by rows; the sharp band should cover 10 to 20 percent of frame height.
- Failure 1, looks like an ordinary high-angle shot: perspective camera with a short lens. Fix with orthographic, or a 100 mm lens and stronger blur for miniature.
- Failure 2, scene floats with no weight: no contact shadows. Fix by lowering the fill and enlarging the key.
- Failure 3, cluttered and unreadable: too many small props. Fix by enlarging props and leaving one third of the floor empty.

## Not available yet

Blender extensions found on extensions.blender.org for this look, none in the worker image and none tried in background mode (GPL-3.0-or-later unless said, so usable only as extensions inside Blender): `isometric_scene_setup` (sets up an isometric scene and renders 2D normal maps; GPL plus MIT).

- Home Builder 5 and Archimesh: parametric rooms, cabinets, doors and windows.
- Building Tools: floors, walls, roofs and balconies by parameters.
- WFC 3D Generator: grid layouts from tile rules, a natural fit for block worlds.
- BagaPie: scatter and array helpers.
- Procedural Terrains: a miniature diorama terrain mode, if it can run headless.
- nodebpy or Geometry Script: grid-snapped generators written as source.
- For the Exploded and cutaway view sub-look: Section Toolbox (to add); today: `blender.render`.
- For the Floating island diorama sub-look: A.N.T. Landscape (to add); today: `blender.render`.
- For the Isometric game tiles sub-look: blender-sprite-render, Isometric Scene Setup (to add); today: `blender.render` > `sandbox.run` (pack).
- For the Isometric room sub-look: Isometric Scene Setup, Archimesh (to add); today: `blender.render`.
- For the Isometric tech illustration sub-look: Isometric Scene Setup (to add); today: `blender.render`.
- For the Tilt-shift miniature sub-look: today: `blender.render` > `ffmpeg.run`.
- For the grade: LUT shelf; measure grade.

Not verified for this page:

- The f-stop range for the miniature look is reasoned from depth-of-field scaling, not rendered here. The room setup comes from another thread's tutorial record. None of the to-add toolkits has run in the worker image.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: Tilt-shift values are general practice; the tutorial covers only the depth pass and compositor basics. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills: isometric-style (MIT).**
- **What it teaches**: orthographic camera with one fixed angle set for the whole project (true isometric has the camera's tilt at 54.736 degrees from vertical with 45 degrees of yaw; a dimetric set must be declared once and never varied per asset); orthographic scale framed with padding; assets judged from the iso angle first; a documented tile footprint (1 by 1, 2 by 2) with pivots at a tile corner or centre by kit rule; strong top and side planes, edge contrast against the ground, height readable without confusion; soft key plus cool fill for dioramas.
- **Agent loop**: define the look (angle set and tile size are constants in the world state), judge (`measure.layout`: tile edges land on the expected 2:1 or 30 degree screen lines).

**From https://www.youtube.com/watch?v=mboMae99d_I (cited; nothing copied).**
- **What it teaches**: An isometric room, built from modifiers. Twan_Olig, 315k views.
  - Square output (2000 x 2000); camera turned 45 degrees about Z; frame a cube so its edges almost touch the border.
  - The room is that cube with two walls and the top removed, a Solidify modifier with even thickness, then a Bevel with several segments (apply the scale if the bevel is uneven). Windows are Boolean differences. Planks and tiles are stacked Array modifiers.
  - Every object gets a bevel. Materials are procedural: a Wave texture through a Color Ramp is the wood grain. Handles and steam are curves with a bevel radius, tapered at the ends.
  - Light: a large area light above (150 W there), a slightly turned pinkish sun at strength 4, a small warm area light at each lamp (20 W), and behind the window an emissive plane at strength 30.
  - Light shafts: a box with a thin Principled Volume that emits a little, cheaper than scattering real light through fog.
- **Operations**: `blender.render`.
- **Agent loop**: write source, render, judge (vertical edges vertical; the room fills the square), add complexity (props one by one).
- **Does not transfer**: nothing.

## Sources

- https://www.reddit.com/r/blender/comments/1rylkw1/ (3D pixel building)
- Exploded and cutaway view: https://www.youtube.com/watch?v=KFb4r8UVO0A
- Exploded and cutaway view: https://www.youtube.com/watch?v=-mlVWDeLtZQ
- Floating island diorama: https://www.youtube.com/watch?v=t_c58ryJ-Sw
- Floating island diorama: https://www.youtube.com/watch?v=peSv5IT5Ve4
- Isometric game tiles: https://www.youtube.com/watch?v=OqwQBWEzcxU
- Isometric game tiles: https://www.youtube.com/watch?v=jEWFSv3ivTg
- Isometric room: https://www.youtube.com/watch?v=yCHT23A6aJA
- Isometric room: https://www.youtube.com/watch?v=puX1RVwHUz4
- Isometric tech illustration: https://www.youtube.com/watch?v=mboMae99d_I
- Isometric tech illustration: https://www.youtube.com/watch?v=j-WegUytMA8
- Tilt-shift miniature: https://www.youtube.com/watch?v=QpeUEK_5Tb0
- Tilt-shift miniature: https://www.youtube.com/watch?v=PsCYjEQJcr0
- Grade: https://www.youtube.com/watch?v=vzbyoSbkc4Y
- Sound: https://en.wikipedia.org/wiki/Monument_Valley_(video_game
- **Practice restated from** https://github.com/arjun988/blender-skills (MIT)
- **Practice restated from** https://www.youtube.com/watch?v=mboMae99d_I (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Isometric and miniature", "isometric room", "world.render.json"
2. **Fix the look** (write sub-look, palette, light, background, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Signature: run `measure.grade` with `style: "isometric-and-miniature"` on each still; it checks four to six object hues (`hues.count` 3 to 12); a coloured set on a plain ground in the shadow side's hue (`hues.chroma_share` at least 40); shapes, not drawn lines (`lines.density` at most 1); clean rendered surfaces (`texture.grain` at most 0.4) · search: "isometric illustration", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Isometric room", "Floating island diorama"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/base.py`, `src/pieces/build.py`, `src/pieces/props.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build base** on its own branch (`src/pieces/base.py`: the base block or island; rendered alone with the trunk's op and params) · ops `blender.preview` · world `world_branch`, `world_change` · check: Read back the camera with `blender.check`: orthographic type and the exact rotation · search: "isometric base"
6. **Build build** on its own branch (`src/pieces/build.py`: walls, buildings and furniture; rendered alone with the trunk's op and params) · ops `blender.preview` · world `world_branch`, `world_change` · check: Read back the camera with `blender.check`: orthographic type and the exact rotation · search: "isometric build"
7. **Build props** on its own branch (`src/pieces/props.py`: props and small figures; rendered alone with the trunk's op and params) · ops `blender.preview` · world `world_branch`, `world_change` · check: Read back the camera with `blender.check`: orthographic type and the exact rotation · search: "isometric props"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `blender.check`, `video.depth` · world `world_change` · check: every item under Checks, legible text included · search: "Isometric and miniature grade", "Isometric and miniature sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`base` builds `src/pieces/base.py`; `build` builds `src/pieces/build.py`; `props` builds `src/pieces/props.py` · merge order: base, then build, then props, from the ground up; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the orthographic camera and tile size are trunk's `src/scene.py`; a placement both changed is decided by the trunk's layout (`escalate`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Isometric room sub-look's values into `src/look.md`, take-b the Floating island diorama values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
