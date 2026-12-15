---
name: abstract-3d-motion-design
title: Abstract 3D motion design
description: Simple shapes, cloth, soft bodies and particles moving in a clean studio space, where the pleasure is in material and timing: showreels, brand films and satisfying loops.
aliases: satisfying loop, oddly satisfying 3d, 3d motion design, abstract 3d, soft body animation, cloth simulation loop, inflated 3d type, marble run, c4d style, abstract loop, 3d shapes animation, 抽象三维, 解压动画
not: Flat designed shapes belong to Motion graphics; transparent and wet surfaces as the subject belong to Glass and liquid gloss.
---

# Abstract 3D motion design

Simple shapes, cloth, soft bodies and particles moving in a clean studio space, where the pleasure is in material and timing and there is no story. It is the look of showreels, brand films and "satisfying" loops.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Abstract ring and spline loops.** No physics: cloned primitives on splines with offset rotation, displacement noise scale 0.5 to 2, metallic or emissive materials, dark set, loop by full rotation. Also called c4d abstract loop, abstract spheres, everyday style. Differs by: Instances on a curve, rotation offset per instance of 360 over count; Noise displacement scale 0.5 to 2, animated by a 4D noise W that returns to start; Dark set, one coloured rim, emissive accents under 5 percent of the frame. Route: Today: `blender.render` (geometry nodes) > `ffmpeg.run`; EEVEE route (GPU machines, being built): The usual engine for this look; glow from the compositor's Glare node. Tell it apart by: First and last frames match (similarity at least 0.98); No simulation in the scene: bake-free, so two renders are identical; At least 60 percent of the frame is dark (brightness under 0.1).
- **Cloth drape and reveal.** One cloth sheet at 100 to 300 quads a side falling over a hidden form; silk settings (bending 0.05), back light for sheen. Also called satisfying cloth, silk drop, fabric reveal. Differs by: Sheet of 100 to 300 quads a side; silk: mass 0.15, tension 5, bending 0.05; Collider `thickness_outer` 0.02; 50 settle frames before the action; Back light at a low angle for sheen. Route: Today: `blender.render` (cloth) or `cloth.drape` > `blender.render`; EEVEE route (GPU machines, being built): Sheen and fine wrinkles read better in Cycles. Tell it apart by: Cloth never passes through the form: minimum distance stays positive; Stretch under 5 percent of rest edge length; At rest by the last frame.
- **Fur and fibre objects.** Hair curves 20,000 to 100,000 per object, length 0.1 to 0.3 of radius, clump and noise; wind or collision combing; strong rim light. Also called fluffy ball, hairy shapes, fuzzy loop. Differs by: 20,000 to 100,000 strands, length 0.1 to 0.3 of radius, 5 to 8 points a strand; Clump 0.3, noise 0.2; root darker than tip; Rim light two stops over key. Route: Today: `hair.batch` > `blender.render`; EEVEE route (GPU machines, being built): Hair draws well in EEVEE with a hair material output of its own. Tell it apart by: Strand count and length in the scene facts match the request; Silhouette is fuzzy: edge width over 6 px at 1080p; Motion follows through: tips lag roots by 2 to 6 frames.
- **Geometry-node pop and grow.** Instances scaled by a travelling field, overshoot 1.2 then settle; no solver; pastel palette; timing on beats of 12 frames. Also called poppin shapes, procedural satisfying, growth loop. Differs by: Scale driven by a moving field with overshoot to 1.2 and settle in 8 to 12 frames; Timing on a 12-frame beat; Three or four palette colours assigned by instance index. Route: Today: `blender.render` (geometry nodes); EEVEE route (GPU machines, being built): The usual engine; fastest route for this look. Tell it apart by: Deterministic: two renders match exactly; Peak scale between 1.1 and 1.3 of rest; Beat spacing constant within one frame.
- **Inflated type and logos.** Flat letters remeshed to quads, cloth pressure 5 to 15 with gravity 0, seams pinned; glossy foil or vinyl material, coat weight 0.5. Also called balloon text, puffy 3d text, inflate effect. Differs by: Text converted to mesh, remeshed to even quads (voxel size about 1/40 of letter height); Cloth pressure 5 to 15, gravity 0, seam vertices pinned by vertex group; Foil: metallic 1, roughness 0.15; vinyl: coat weight 0.5. Route: Today: `blender.render` (cloth pressure on text mesh); EEVEE route (GPU machines, being built): Good fit; reflections need ray tracing on. Tell it apart by: The word stays legible: text read back by `measure.layout` or a reader matches; Silhouette grows 10 to 25 percent over the flat letters, not more; No letter intersects its neighbour.
- **Marble run and ball course.** Hundreds to thousands of rigid balls on rails; palette by ball; locked wide camera; loop length equals emit period; friction 0.3, bounce 0.4. Also called marble race, balls on escalator, ball loop. Differs by: Ball radius 0.02 to 0.05 m, mass by density; rails as static colliders with friction 0.3; Emit one ball every N frames; render N-frame multiples so the loop closes; Camera locked or one slow dolly; depth of field off for wide courses. Route: Today: `physics.batch` > `blender.render` > `ffmpeg.run`; EEVEE route (GPU machines, being built): Good fit: many small glossy balls draw fast; use soft shadows with jitter. Tell it apart by: Every ball leaves the frame or reaches the collector: none at rest on the course at the end; Frame 1 and frame N+1 match (similarity at least 0.98); No ball passes through a rail: minimum ball-to-rail distance never negative in `physics.measure`.
- **Soft body squeeze.** Cloth with internal pressure 2 to 8 squeezed through gaps or presses; subsurface 0.1; self-collision on; slow 0.5x timing. Also called oddly satisfying soft body, squishy, puffy shapes. Differs by: Cloth with `use_pressure`, `uniform_pressure_force` 2 to 8, self-collision on, quality 10 or more; Press or gap 60 to 80 percent of the shape's width; Playback at half speed; subsurface weight 0.1. Route: Today: `blender.render` (cloth with pressure); EEVEE route (GPU machines, being built): Fine for the look; subsurface is approximate. Tell it apart by: Volume returns to within 5 percent of rest after the squeeze; No self-intersection visible at the tightest frame; Motion settles: speed under 1 percent of peak in the last 12 frames.

## What makes it read

1. One large soft key light. An area light at least twice the width of the subject, so shadows have a wide penumbra and no hard edge.
2. A seamless backdrop: floor and wall are one curved surface (a cyclorama), or a single flat colour with a soft contact shadow. No horizon line.
3. Three to five colours in total, one of them an accent used on under 15 percent of the frame.
4. Materials are satin, not mirror and not chalk: roughness 0.3 to 0.5, with a little subsurface (0.05 to 0.2) on soft things or a clearcoat on hard things.
5. Every edge is bevelled. A bevel of 1 to 3 percent of the object's size catches a highlight; a sharp CG edge breaks the look at once.
6. Motion is eased and overlapped. Nothing starts or stops on the same frame as its neighbour; offsets of 2 to 6 frames run through a group.
7. Shallow depth of field on close shots (f/1.8 to f/4 at 50 to 85 mm), with the focus on the action.
8. For loops, frame N+1 equals frame 1: positions, rotations, simulation state and camera all match.

## Define the look first

- **Palette**: three to five colours. Default: an off-white backdrop (#EDEAE4), two pastels and one saturated accent taken from the brand.
- **Material family**: satin plastic, soft rubber, brushed metal, frosted glass or fabric. Default: satin plastic, roughness 0.4.
- **Light**: one key, one fill, optional rim. Default: key area light 4 m wide at 45 degrees above and to the side, fill at one quarter of its power from the other side.
- **Camera**: locked, slow push, or orbit. Default: locked 50 mm, slight downward tilt of 10 to 20 degrees; orthographic for kinetic rigs.
- **Motion source**: keyframes, simulation, or a field. Default: keyframes with whole-turn rotations; add one simulated element at most.
- **Loop or one-shot**: default a loop of 240 to 300 frames at 30 fps, square 1080 by 1080 for social, 16:9 for a brand film.
- **Texture**: default none; a faint noise bump (strength 0.02) only on large flat surfaces.

## Build it

### Cycles route

1. Set the scene: 30 fps, Cycles, 128 to 256 samples with denoising, Filmic or AgX view transform with medium-high contrast.
2. Build the backdrop: a plane extruded up and bevelled with a 1 m radius, shade smooth. Give it the backdrop colour at roughness 0.6.
3. Model with primitives plus a Bevel modifier (width 1 to 3 percent, 3 segments) and a Subdivision modifier where the form is round.
4. Materials with the Principled BSDF: base colour from the palette, roughness 0.3 to 0.5, subsurface weight 0.05 to 0.2 for soft things, coat weight 0.5 with coat roughness 0.1 for hard things.
5. Light: one area light sized to twice the subject, plus a world colour at strength 0.2 to 0.4 as fill. Preview with `blender.preview` before any final frames.
6. Animate. For loops use rotations that are whole turns over the loop length with linear interpolation, and position moves that return to the start with Bezier easing. A Cycles modifier on F-curves repeats a short motion.
7. Many pieces: Geometry Nodes. Distribute or grid points, Instance on Points, and drive rotation or scale from a Noise Texture whose fourth (W) input is animated. For a looping noise, move the sample position around a circle (radius r, angle = 2 pi times frame over loop length) instead of along a line.
8. One simulation, baked. Rigid bodies: set the collision shape to Convex Hull, collision margin 0.001 to 0.01 m, 10 to 20 substeps a frame. Cloth: quality 8 to 12, self-collision on. Soft bodies that squeeze: use the Cloth modifier with internal pressure rather than the Soft Body modifier. Bake every cache to disk before rendering; an unbaked simulation differs from one machine to the next.
9. Looping a simulation: run it for the loop length plus a pre-roll, render frames after the pre-roll, and cross-fade the last 12 to 24 frames into the first in the edit (`ffmpeg.run`, `xfade` or a blend of the two ranges). Only kinematic motion loops exactly without a cross-fade.
10. Render with `blender.render`; send the whole frame range as one call.

### EEVEE route (GPU machines, being built)

This look is usually made in EEVEE; keep the Cycles route above for today and for CPU machines. Names below are confirmed in Blender's source.
- Engine: `scene.render.engine = 'BLENDER_EEVEE'`; `scene.eevee.taa_render_samples` 32 to 64.
- Soft bounce light: `scene.eevee.use_raytracing = True` with `ray_tracing_method = 'SCREEN'`, and `use_fast_gi = True` for the colour bleed between pastel shapes. There is no Bloom setting; add glow with a Glare node in the compositor.
- Shadows: `scene.eevee.use_shadows = True`, `shadow_ray_count` 2 to 3, `shadow_step_count` 6; per light `use_shadow`, `shadow_soft_size` for softness, `use_shadow_jitter = True` with `shadow_jitter_overblur` 10 to 20 for wide soft lights.
- Materials: the same Principled BSDF values; subsurface is approximate in EEVEE, so judge softness on a preview.
- Engine differences: Shader-to-RGB (for banded toon shading of these shapes) works only in EEVEE; Light Path tricks and shadow caustics only in Cycles.

### In a page or shader

- Three.js in a HyperFrames page works for instanced fields and kinetic rigs without soft shadows that matter: `MeshPhysicalMaterial` with roughness 0.4 and clearcoat 0.5, a `RoomEnvironment` or a library HDRI as the environment, one `RectAreaLight`, soft shadow maps or baked contact shadows. Drive everything from the page's seek time so the capture is exact.
- `web.capture` draws with software WebGL. Keep instances under about 20,000 and avoid real-time refraction and screen-space effects.
- `glsl.render` suits ray-marched soft shapes: signed-distance primitives joined with a smooth minimum (k = 0.1 to 0.4), one soft shadow march and a three-colour palette. Loop by making time enter only through sine and cosine of 2 pi t over the loop length.

### From a physics op

- `physics.run` (MuJoCo) gives exact rigid mechanics for marble runs, dominoes and pendulums: write the MJCF, step it, read the positions and key them onto Blender objects. `physics.batch` runs many start states so the agent can choose the take in which the trick lands.
- `particles.batch` gives fluid blocks to pour or splash; pick the row that reads best, then mesh it (see the liquid surfacing spec).

### Grade and finish

- **View transform:** AgX with look Medium High Contrast, or Khronos PBR Neutral for candy colours.
- **Contrast:** Soft studio light, large area lights or an HDRI; gentle contrast with glossy highlights allowed to reach 0.95.
- **Palette and saturation:** Two or three hues with smooth gradients; saturation 0.5 to 0.75; coloured shadows from coloured light, not from the grade.
- **Texture and order:** Bloom on highlights (Glare Bloom, threshold 1.0, low mix), soft depth of field, slight vignette, grain 0.1 to remove gradient banding. Chromatic aberration very low.
- **Measure:** No banding on gradients after encode; highlights below 0.98; loop pieces: first and last frame statistics identical.
- **Apply with:** `blender.render` (AgX, Glare, Defocus), `sandbox.run` (LUT), `media.transcode`.

### Sound

- **Palette:** Satisfying, tactile, close: soft squishes, rubbery stretches, glassy taps, rolling balls, fizz and crackle, a low hum as forms inflate. Each material gets one consistent voice. Music is minimal: a deep pad, a slow sub pulse, sparse bell tones; or no music at all.
- **Tempo and rhythm:** No tempo is needed; for loops, make the sound exactly loop-length. With music, 70 to 100 bpm.
- **Mix and effects:** Very close and detailed, as if the microphone touched the object. Boost 2 to 8 kHz for texture, add sub at 40 to 60 Hz on heavy contacts, keep the bed 10 dB under. Sync within one frame; these films fail on late contacts. -16 LUFS.
- **Made with:** `foley.events` from simulation contacts (pitch and level by impact energy), `sound.design`, `sound.patch` (granular textures), `mix.build`. Library: effects.

### Operations and skills used today

`blender.render`, `blender.preview`, `blender.check`, `physics.run`, `physics.batch`, `particles.batch`, `hair.batch`, `glsl.render`, `web.capture`, `measure.visual`, `ffmpeg.run`; library HDRIs (1,015, CC0), materials and textures.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One soft glossy shape squeezes and settles on a seamless backdrop, 24 frames.",
  "style": "Abstract 3D motion design",
  "checks": [
    "the form reads as one shape at 160 px wide",
    "three or fewer hues cover 90 percent of the frame",
    "frame 24 equals frame 1"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 24,
    "samples": 8
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then adds a curved backdrop, one subdivided rounded form with a glossy material (roughness 0.2) in one saturated colour, a large soft area light and a rim, a 70 mm camera, and keys the form's scale from 1.0 to 0.8 to 1.05 to 1.0 with eased curves.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** `image.sheet` of frames 1, 8, 16 and 24; `measure.visual` of frame 24 against frame 1.

## Motion

- 30 fps on ones. 24 fps when the piece sits in a film. 60 fps only for interface-like kinetic rigs.
- Each action lasts 30 to 70 frames, with a 6 to 12 frame hold between actions so the eye resets.
- Ease in and out on everything keyframed. Overshoot of 3 to 8 percent on arrivals for a rubbery feel, none for a precise mechanical feel.
- Camera: locked, or one slow move of under 10 percent of the frame width over the whole shot. Never a hand-held shake.
- A loop is 8 to 10 seconds. Shorter loops feel like a GIF; longer ones lose viewers before the repeat.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Keep energy conservation and let Fresnel add edge reflection; do not fake it. | `blender.preview`, `measure.layout`, `blender.render`, `measure.grade` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Choose one behaviour and drive it with a sine: set amplitude and period in frames. | `measure.visual`, `physics.run` | `measure.visual`: first and last frames match for loops (`measure.visual`) |
| `sound` | Mark beats on the timeline first (`music.beats`) and animate to the marks. | `music.beats`, `foley.events`, `sound.design`, `sound.patch` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | View transform: AgX with look Medium High Contrast, or Khronos PBR Neutral for candy colours. | `media.verify`, `blender.render`, `sandbox.run`, `media.transcode` | `media.verify`: `media.verify` reports size and frames |

## Loop

**Look brief.** Abstract 3D motion design adds these lines to `src/look.md`, each with a value: palette, material family, light, camera, motion source, loop or one-shot, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes abstract 3d motion design look right"}`; `docs_list {q: "what goes wrong with abstract 3d motion design"}`; `docs_list {q: "how do I check abstract 3d motion design is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): **Loop seam**: compare the first frame with the frame after the last using `measure.visual`. They should match as closely as two adjacent frames do; **Palette**: count dominant colours in three sampled frames; more than five means stray colours came in; **Clipping**: under 0.5 percent of pixels at pure white, and no pure black outside deep creases. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: **Loop seam**: compare the first frame with the frame after the last using `measure.visual`. They should match as closely as two adjacent frames do · 2 the full palette, line and light on that still, check: **Palette**: count dominant colours in three sampled frames; more than five means stray colours came in · 3 motion at the look's own cadence (lookup), check: **Clipping**: under 0.5 percent of pixels at pure white, and no pure black outside deep creases · 4 texture, grade and finish (lookup), check: **Motion continuity**: no single frame where the mean frame difference jumps to more than three times its neighbours (a pop); every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: word faces in a colour 3:1 from the backdrop; extrusion sides darker than the faces.
Measure on the render:
- Signature: run `measure.grade` with `style: "abstract-3d-motion-design"` on each still; it checks three to five colours, mostly pastel (`hues.count` at most 3); an off-white backdrop (`hues.chroma_share` at most 30); soft studio light falling across satin forms (`tone.levels` at least 18); no drawn lines (`lines.density` at most 1); clean satin surfaces, no paper or grain (`texture.grain` at most 0.4); shading that turns across the forms, not flat cels (`tone.smooth_share` at least 0.8). A take that fails it does not read as this style, however its colours look.
- **Loop seam**: compare the first frame with the frame after the last using `measure.visual`. They should match as closely as two adjacent frames do.
- **Palette**: count dominant colours in three sampled frames; more than five means stray colours came in.
- **Clipping**: under 0.5 percent of pixels at pure white, and no pure black outside deep creases.
- **Motion continuity**: no single frame where the mean frame difference jumps to more than three times its neighbours (a pop).
- **Framing**: the action stays inside the central 80 percent of the frame for social crops.

Common failures:
1. Hard, small shadows. Fix: enlarge the area light and move it closer.
2. A loop pop from simulation state. Fix: cross-fade, or replace the simulation with keyframed motion for the final half second.
3. Rigid bodies that jitter at rest. Fix: raise substeps, lower the collision margin, enable deactivation, or key the pieces to sleep.

## Not available yet

- ZOZO contact solver: cloth and soft shells in tight contact that do not pass through each other, the core of squeeze and drape shots.
- splashsurf: turns `particles.batch` output into a renderable liquid surface.
- Geometry Script: Geometry Nodes trees written as Python functions, which suits an agent better than building node links by hand.
- Cell Fracture and H-Style RBD Nodes: pre-broken pieces for the "cut" and "crumble" beats.
- Molecular Plus: grain and sand-like particle piles inside Blender.
- Newton cloth solvers: GPU cloth when many variants are needed.
- For the Abstract ring and spline loops sub-look: Geometry Script.
- For the Cloth drape and reveal sub-look: ZOZO contact solver (ppf-contact-solver).
- For the Geometry-node pop and grow sub-look: Geometry Script.
- For the Inflated type and logos sub-look: Blender cloth modifier through bpy.
- For the Soft body squeeze sub-look: ZOZO contact solver (ppf-contact-solver), Blender cloth modifier through bpy.
- For the grade: LUT shelf; measure grade.

Not verified for this page:

- Nothing here was rendered. Values come from tutorials for Blender 3.x and 4.x and from general practice; the Principled BSDF input names used here (`Base Color`, `Roughness`, `Subsurface Weight`, `Coat Weight`) are confirmed in Blender's source.
- Cloth with internal pressure as the soft-body route is common advice, not tested here.
- The instance limit for `web.capture` is an estimate.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From naranyala/awesome-threejs-vfx (no licence: index and cite) and its entries PavelDoGreat/WebGL-Fluid-Simulation (MIT), pmndrs/postprocessing, Alchemist0823/three.quarks, amandaghassaei/gpu-io.**
- For an abstract motion piece in `web.capture`, the families that make the genre are: GPU particles driven by a curl-noise field held in a framebuffer texture (FBO particles), a 2D stable-fluids pass used as a displacement or colour field under 3D forms, and a post chain (bloom, depth of field, chromatic offset, grain).
- All state must come from the seek time: step a fixed number of sub-steps per frame from frame 0, or bake the field to a texture sequence first; pointer-driven demos must be given a scripted pointer path.
- WebGPU and compute-shader entries do not run in our capture (SwiftShader WebGL): choose the WebGL2 FBO versions.
- Agent loop: **look up** (pick the family), **write source**, **add complexity** (form → field → particles → post). Not checked: licences of entries other than the fluid simulation.

## Sources

- https://www.youtube.com/watch?v=dZBHS1tTE6s and https://www.youtube.com/watch?v=0yA49cwE_V4
- https://www.youtube.com/watch?v=ulg89hTvW4Q (rigid bodies and fracture), https://www.youtube.com/watch?v=5Fc_pofi2Zk (cloth values)
- https://www.reddit.com/comments/1rck8qs, https://www.reddit.com/comments/1wlmwti, https://www.reddit.com/comments/1ur9ix2
- Abstract ring and spline loops: https://www.youtube.com/watch?v=7FdoEt9arIk
- Abstract ring and spline loops: https://www.youtube.com/watch?v=7tt8LpwZbiA
- Cloth drape and reveal: https://www.youtube.com/watch?v=H4ePSTpwEf8
- Cloth drape and reveal: https://www.youtube.com/watch?v=ES0HHw87zTw
- Fur and fibre objects: https://www.youtube.com/watch?v=tNZcI_3iFUI
- Fur and fibre objects: https://www.youtube.com/watch?v=kT3FpmhB4vE
- Geometry-node pop and grow: https://www.youtube.com/watch?v=ARKadD7yZWA
- Inflated type and logos: https://www.youtube.com/watch?v=ObiestNljsI
- Inflated type and logos: https://www.youtube.com/watch?v=yXX0jX7OYVY
- Marble run and ball course: https://www.youtube.com/watch?v=o6Lln7euWXE
- Marble run and ball course: https://www.youtube.com/watch?v=vyLcAYfbJ_k
- Soft body squeeze: https://www.youtube.com/watch?v=skNpr4sy5p0
- Soft body squeeze: https://www.youtube.com/watch?v=6Dtwhd1N0bY
- Grade: https://www.youtube.com/watch?v=vzbyoSbkc4Y
- Grade: https://www.youtube.com/watch?v=yRtsx51PW9M
- Sound: https://en.wikipedia.org/wiki/Autonomous_sensory_meridian_response
- **Practice restated from** https://github.com/naranyala/awesome-threejs-vfx (licence as declared)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Abstract 3D motion design", "satisfying loop", "world.render.json"
2. **Fix the look** (write palette, material family, light, camera, motion source, loop or one-shot, texture to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Signature: run `measure.grade` with `style: "abstract-3d-motion-design"` on each still; it checks three to five colours, mostly pastel (`hues.count` at most 3); an off-white backdrop (`hues.chroma_share` at most 30); soft studio light falling across satin forms (`tone.levels` at least 18); no drawn lines (`lines.density` at most 1); clean satin surfaces, no paper or grain (`texture.grain` at most 0.4); shading that turns across the forms, not flat cels (`tone.smooth_share` at least 0.8) · search: "oddly satisfying 3d", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Geometry-node pop and grow", "Soft body squeeze"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/form.py`, `src/pieces/set.py`, `src/pieces/light.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build form** on its own branch (`src/pieces/form.py`: the hero form and its animation; rendered alone with the trunk's op and params) · ops `blender.preview`, `physics.run`, `particles.batch` · world `world_branch`, `world_change` · check: **Loop seam**: compare the first frame with the frame after the last using `measure.visual`. They should match as closely as two adjacent frames do · search: "abstract 3d motion design form"
6. **Build set** on its own branch (`src/pieces/set.py`: floor, backdrop and camera move; rendered alone with the trunk's op and params) · ops `blender.preview`, `physics.run`, `particles.batch` · world `world_branch`, `world_change` · check: **Loop seam**: compare the first frame with the frame after the last using `measure.visual`. They should match as closely as two adjacent frames do · search: "abstract 3d motion design set"
7. **Build light** on its own branch (`src/pieces/light.py`: lights and world colour; rendered alone with the trunk's op and params) · ops `blender.preview`, `physics.run`, `particles.batch` · world `world_branch`, `world_change` · check: **Loop seam**: compare the first frame with the frame after the last using `measure.visual`. They should match as closely as two adjacent frames do · search: "abstract 3d motion design light"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `measure.visual` · world `world_change` · check: every item under Checks, legible text included · search: "Abstract 3D motion design grade", "Abstract 3D motion design sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`form` builds `src/pieces/form.py`; `set` builds `src/pieces/set.py`; `light` builds `src/pieces/light.py` · merge order: set first (it fixes the camera), then form, then light; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: frame ranges belong to the trunk's `src/scene.py`; a simulation cache never merges and is rebuilt (`recompute`) from the merged scripts. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Geometry-node pop and grow sub-look's values into `src/look.md`, take-b the Soft body squeeze values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
