---
name: shader-and-generative
title: Shader and generative
description: The picture is computed by a program from numbers, with nothing drawn by hand or modelled: fragment shaders, signed-distance scenes, particles, noise fields and rule systems.
aliases: generative art, creative coding, fragment shader, shadertoy style, ray marching, raymarching, signed distance, sdf art, flow field, fractal, noise gradient, code art, 着色器艺术, 生成艺术
not: Line-only output for a pen belongs to Plotter and geometric line art; modelled 3D scenes belong to the 3D styles.
---

# Shader and generative

The picture is computed by a program from numbers, with nothing drawn by hand or modelled. It covers fragment shaders, signed-distance scenes, particles, noise fields and rule systems.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Audio-reactive visuals.** Shader inputs driven by band energies and beats from the track, smoothed 100 to 200 ms. Also called music visualizer shader, vj loops. Differs by: Band energies (bass, mid, high) and beat times from `sandbox.run` with librosa; Smooth 100 to 200 ms; map to one or two parameters only; Bake values per frame into the shader as constants or into the page as an array; Beat pulses decay over 150 ms; Mux with the track at the end. Route: `sandbox.run` (librosa) > `glsl.render` (uniforms baked per frame). Tell it apart by: Brightness correlates with bass energy (above 0.5); Video length equals audio length; Against Noise gradients: parameters follow the track.
- **Flow fields.** Thousands of particles follow a noise angle field and leave thin trails at low opacity. Also called flow field art, particle trails. Differs by: 2,000 to 20,000 particles; step 1 to 2 px; Angle from noise at scale 0.002 to 0.005 times 2 pi; Line alpha 5 to 15%, width 1 px; Run 200 to 600 steps; draw accumulates; State recomputed from the frame number. Route: `sandbox.run` or `web.capture` (canvas). Tell it apart by: Ink coverage rises frame to frame; Same seed gives an identical still; Against Flow-field line plots: translucent accumulation, not clean single lines.
- **Fractals.** Iterated formulas with smooth colouring; zooms need care with precision past 1e-5. Also called mandelbrot zoom, fractal animation. Differs by: Escape-time iteration 100 to 500; smooth colouring by fractional iteration; Zoom is exponential in time; Single precision limits zoom to about 1e-5; Cosine palette cycled slowly; Julia sets animate by moving the constant on a small circle. Route: `glsl.render`. Tell it apart by: Self-similar detail at two scales; Determinism of stills; Against Noise gradients: sharp filaments.
- **Generative geometry.** Seeded rules place shapes on grids with controlled randomness; output as stills or slow loops. Also called creative coding, generative poster. Differs by: Seeded rules place shapes on a grid of 6 to 20 cells; Controlled randomness: choose from 3 to 5 options per cell; Palette of 4 to 6 colours; Output stills at print size, or slow loops; Seed and parameters written into the file. Route: `sandbox.run` or `web.capture` (p5.js). Tell it apart by: Same seed gives the same file; Ten seeds give ten different stills; Against Geometric abstract flat: rule-made variation, not choreographed.
- **Noise gradients.** Two or three octaves of slow domain-warped noise through a cosine palette; no edges. Also called gradient mesh background, aurora gradient, lava lamp. Differs by: Two or three octaves of simplex noise, domain-warped twice; Cosine palette with four constants; Motion on a circle in noise space; loop 8 to 12 s; Grain 3%; No shapes or edges. Route: `glsl.render`. Tell it apart by: Edge energy is low (no hard lines); Loop seam under 0.01; Against Gradient flat: no silhouettes at all.
- **Ray-marched distance fields.** Shapes from distance functions marched 64 to 128 steps, smooth unions, soft shadows; no meshes. Also called raymarching, sdf art, shadertoy 3d. Differs by: 64 to 128 steps; stop under 0.001 or beyond 20 units; Smooth union k 0.1 to 0.5; Normals by central differences, epsilon 0.001; Soft shadow 16 to 24 steps; ambient occlusion 5 samples; On the CPU renderer keep to 960 by 540 and enlarge. Route: `glsl.render`. Tell it apart by: A depth-like gradient exists (not a flat pattern); Loop seam under 0.01; Against Noise gradients: lit 3D forms with shadows.

## What makes it read

1. One system per piece. A flow field with a fractal with particles reads as noise.
2. A limited palette: 3 to 6 colours, or one cosine palette, on a chosen ground.
3. Everything comes from one seed, written in the file, so the piece can be redrawn.
4. Detail at more than one scale: a large form, a medium rhythm and fine texture.
5. Loops are seamless: every time term completes a whole number of cycles in the loop length.
6. Motion is slow enough to follow: features move under 5% of frame width a second unless the piece is a beat-synced visual.
7. Edges are anti-aliased (smoothstep over one pixel in shaders; thin strokes with alpha in 2D).
8. A finish layer: vignette of 10 to 20%, grain of 2 to 4%.

## Define the look first

- System: which of the sub-looks. Default a 2D domain-warped noise shader, because it works in `glsl.render` today.
- Palette: default a cosine palette `a + b * cos(6.28318 * (c * t + d))` with four vec3 constants written at the top of the file.
- Seed: one integer, default 1.
- Loop length: default 8 seconds at 30 fps.
- Camera (3D): slow orbit, one full turn per loop, or fixed.
- Light (3D): one key direction, soft shadow, ambient occlusion, fog to the ground colour.
- Texture: grain 3%.

## Build it

### Cycles route

Geometry Nodes for instanced fields and procedural forms. Use it when the generative form needs real light and material.

### In a shader

The op renders one GLSL ES 3.0 fragment shader on CPU (SwiftShader), Shadertoy style (`mainImage` with `iTime`, `iResolution`, `iFrame`) or plain (`main` with `u_time`, `u_resolution`). Params: `shader`, `fps`, `width`, `height`, `seconds`, `still`, `channel0` to `channel3` (PNG pictures read as `iChannel0` to `iChannel3`) and `buffer_a` to `buffer_d` (more fragment shaders, run in that order each frame into half-float targets read as `iBufferA` to `iBufferD`). A buffer that reads itself sees its own last frame, so state carries: a fluid, reaction-diffusion, trails, feedback blur. A buffer keeps its alpha; a seek replays from frame 0.
1. Start with `still` (a boolean: one frame at t = 0, `out/frame.png`) at 640 by 360 to tune the look; to see other moments, render a short low-resolution video.
2. 2D patterns: `uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y`; take tested noise with `noise` instead of pasting it (`["simplex3d"]` for `snoise(vec3)`, `["classic3d"]` for `cnoise` and the tiling `pnoise`, `["cellular2d"]` for `cellular(vec2)` cells, `["psrdnoise2d"]` for tiling flow noise); warp with `p += 0.5 * vec2(snoise(vec3(p, t)), snoise(vec3(p + 5.2, t)))` two or three times; colour through the palette.
3. Raymarching: 64 to 96 steps, stop at distance under 0.001 or over 20; shapes from distance functions joined with smooth minimum (k 0.1 to 0.5); normal by central differences with epsilon 0.001; soft shadow with 16 to 24 steps; ambient occlusion with 5 samples.
4. Loop: replace `iTime` with `T = 6.28318 * iTime / LOOP` and move through noise on a circle (`vec2(cos(T), sin(T)) * r`), never linearly. With `noise: ["psrdnoise2d"]`, `psrdnoise(p, period, T)` loops by itself: its gradients turn once per loop, so frame 0 and frame LOOP match, and `period` makes the pattern tile.
5. Cost: CPU rendering is slow for raymarching. Keep 1080p raymarched pieces to 96 steps and no more than 2 octaves of 3D noise per step, or render at 960 by 540 and upscale.

### In a page

Use for particles, flow fields, agents and anything that needs state. State must be recomputed from the frame number: run the simulation from frame 0 to frame n inside the draw for time t, cached forward (keep the last state and advance if the requested frame is the next one; restart if the capture seeks backwards). Use a seeded random (mulberry32) and never `Math.random` or the clock. p5.js and D3 are carried in `vendor/`. Flow field defaults: noise scale 0.002 per pixel, 5,000 to 20,000 strokes, step 1 px, stroke alpha 0.1 to 0.3, width 1 px.
WebGL shaders in a page (three.js `ShaderMaterial` with render targets) give multipass and feedback today, at SwiftShader speed.

### As frames from Python

numpy for reaction-diffusion (Gray-Scott with feed 0.035 to 0.06, kill 0.06 to 0.065 on a 256 to 512 grid, 10 to 20 steps a frame), attractors (accumulate millions of points into a histogram and tone-map with log), and cellular automata. Save PNG frames and encode with ffmpeg.

### On footage

To hold a flow field or particle trails to moving footage, advect them with the footage's own motion: `video.flow_raft` writes every pixel's motion per frame pair (`flow.npz`, source px, with an `agrees` lane); step each particle by the flow under it and let it die where `agrees` is 0.

A shader cannot read footage today. Generative overlays are rendered separately and blended with `ffmpeg.run` (`blend=all_mode=screen` or `overlay`).

### Grade and finish

- **View transform:** None by default; apply a tone curve in the shader (ACES-fitted or Reinhard) when computing in linear light, then gamma 2.2.
- **Contrast:** Chosen in code: map values through `smoothstep` ranges; keep blacks at 0.02 to 0.05 for glow pieces.
- **Palette and saturation:** Cosine palettes (a + b·cos(2π(c·t + d))) or a fixed list; two to four hues. Saturation is free; keep one dominant hue.
- **Texture and order:** In the same shader, last: vignette, then film grain from a per-frame hash at 2 to 4 %, which also removes banding. Bloom by a blurred bright pass when wanted.
- **Measure:** No banding (gradient steps under 1/255 after dither); loop closure; mean luma stable across frames unless intended.
- **Apply with:** `glsl.render`, `web.capture`.

### Sound

- **Palette:** Sound made the way the picture is made, by rule: evolving drones, granular clouds, FM tones, filtered noise, Euclidean drum patterns, slowly shifting chords. Ambient, minimal techno or generative music whose parameters can share the shader's own values.
- **Tempo and rhythm:** Either beatless, or 120 to 130 bpm four-on-the-floor. Loops: the music's length equals the picture loop.
- **Mix and effects:** Wide and deep: long reverb and delay, slow filter sweeps tied to a visual parameter, sub held mono below 120 Hz. -16 LUFS for ambient pieces, -14 for beat-driven ones.
- **Made with:** `sound.patch` (granular, FM), `music.midi` written by a pattern script in `sandbox.run`, `music.render` (Surge XT), `mix.build`. To add: isobar for patterns, SuperCollider non-realtime for richer synthesis.

### Operations and skills used today

`glsl.render`, `web.capture`, `web.snapshot`, `sandbox.run`, `measure.visual`, `ffmpeg.run`; vendored p5.js, D3, three.js; skills `render-box-glsl`, `render-box-timefunc`, `render-box-threejs`, `render-box-procedural`.

### Worked source

A first-test source for this style is in `examples/common/grid/shader-and-generative/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A seeded field of moving colour that loops exactly in two seconds.",
  "style": "Shader and generative",
  "checks": [
    "61 frames at 512 by 512",
    "frame 60 equals frame 0",
    "two runs with one seed are identical"
  ],
  "op": "glsl.render",
  "params": {
    "shader": "src/loop.glsl",
    "width": 512,
    "height": 512,
    "seconds": 2.04,
    "fps": 30
  },
  "sources": [
    "src/look.md",
    "src/loop.glsl"
  ]
}
```

- `src/look.md`: the look brief, with the seed.
- `src/loop.glsl`: one fragment shader whose every periodic term has a whole number of cycles in 2 seconds, with the seed as a constant.

**Pull.** `glsl.render` with the recipe's parameters writes `out/shader.mp4`.
**Judge first.** `measure.visual` of frame 60 against frame 0, and between two runs; `image.sheet` of six frames for the look.
**Worked source.** `examples/common/grid/shader-and-generative/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

30 fps for loops, 60 only on request. On ones. Parameters drift with sine and noise; no cuts inside a piece. For music visuals, drive one or two parameters from band energies read in `sandbox.run` (librosa is in the image) and baked into the page or shader as an array.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Write the rules as one sentence: unit, variation, constraint. | `glsl.render`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Render with `glsl.render`; loop by taking t from 0 to 1 over the exact duration and sampling noise on a circle, then check with `media.verify`. | `glsl.render`, `media.verify`, `sandbox.run`, `measure.visual` | `media.verify`: `media.verify` reports the declared size and fps |
| `sound` | Tempo and rhythm: Either beatless, or 120 to 130 bpm four-on-the-floor. Loops: the music's length equals the picture loop. | `sound.patch`, `music.midi`, `sandbox.run`, `music.render` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | View transform: None by default; apply a tone curve in the shader (ACES-fitted or Reinhard) when computing in linear light, then gamma 2.2. | `measure.visual`, `glsl.render`, `web.capture` | `measure.visual`: same seed gives identical frames (`measure.visual`) |

## Loop

**Look brief.** Shader and generative adds these lines to `src/look.md`, each with a value: system, palette, seed, loop length, camera (3d), light (3d), texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes shader and generative look right"}`; `docs_list {q: "what goes wrong with shader and generative"}`; `docs_list {q: "how do I check shader and generative is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Loop seam: `measure.visual` between the first frame and the frame one loop later; the difference must be at the noise floor; Determinism: two stills at the same time are identical; Coverage: no more than 60% of pixels at the ground colour, and luminance standard deviation over 0.08, so the frame is not empty or flat. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: loop seam: `measure.visual` between the first frame and the frame one loop later; the difference must be at the noise floor · 2 the full palette, line and light on that still, check: determinism: two stills at the same time are identical · 3 motion at the look's own cadence (lookup), check: coverage: no more than 60% of pixels at the ground colour, and luminance standard deviation over 0.08, so the frame is not empty or flat · 4 texture, grade and finish (lookup), check: palette: cluster count after quantising to 5 bits is in the expected range; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: words outlined or on a plate when the field behind them runs through every hue.
- Loop seam: `measure.visual` between the first frame and the frame one loop later; the difference must be at the noise floor.
- Determinism: two stills at the same time are identical.
- Coverage: no more than 60% of pixels at the ground colour, and luminance standard deviation over 0.08, so the frame is not empty or flat.
- Palette: cluster count after quantising to 5 bits is in the expected range.

Common failures:
- Visible seam: a time term with a non-integer cycle count. List every use of time and check each period.
- Banding in dark gradients: add 1/255 of noise before output.
- Timeouts on CPU: halve resolution or steps, and render stills first to find the cost.

## Not available yet

- Shader Skills and GLSL Studies: a function library (noise, distance functions, lighting) for the skill.
- webgl-noise: self-contained noise functions.
- ModernGL: headless OpenGL from Python with framebuffers for feedback and simulation.
- canvas-sketch and thi.ng/umbrella: seeded random, palettes and geometry helpers for pages.
- Shader Park: short sculpting code that compiles to distance-field shaders.
- sdf (Python): meshes from distance functions when the form must go to Blender.
- For the Flow fields sub-look: canvas-sketch, thi.ng/umbrella.
- For the Fractals sub-look: GLSL Studies.
- For the Generative geometry sub-look: canvas-sketch, vsketch.
- For the Noise gradients sub-look: webgl-noise (with psrdnoise), Shader Skills.
- For the Ray-marched distance fields sub-look: Shader Skills, GLSL Studies, sdf (Python).
- For the grade: glsl-film-grain; coloraide.

Not verified for this page:

- `glsl.render`'s channel and buffer inputs were written on 14 Dec and checked only by their page script and a unit test; no browser has run a buffer pass yet.
- Nothing was rendered. The step counts that fit within the op's time on SwiftShader are estimates from the op's stated 1.2 seconds per output second for simple shaders; heavy raymarching may be many times slower.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read for grading shaders; these are common shader conventions. Nothing was rendered.
- Sound: round-one record (articles); no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From anthropics/skills: algorithmic-art (Apache-2.0).**
- **What it teaches**:
  - Two steps, in this order. First write the look as a short "algorithmic philosophy": a named movement of one or two words and four to six paragraphs on how form emerges (process, behaviour, rule), with no code. Then express it in a seeded sketch.
  - The sketch is about 90% algorithm and 10% parameters; the parameters are the few the philosophy names (counts, scales, speeds, palette).
  - Always a seed, shown and settable; the same seed gives the same picture; next and previous seed controls let a person explore.
  - One self-contained page from a fixed viewer template: seed block and actions fixed, parameter controls generated from the sketch.
- **Agent loop**: define the look (this is the clearest online example of look-before-code for generative work), then add complexity by parameter, compare across seeds.
- **Does not transfer**: p5 from a CDN (ours is in `vendor/`, per the `web.capture` row) and the chat-artifact viewer. In Render Box the philosophy is the look brief in the world state, the seed and parameters are source, `web.snapshot` renders one seed and `image.sheet` tiles several for the compare step.

**From swyxio/skills/threejs-procedural-vfx (MIT).**
- **What it teaches**:
  - Design an effect as four parts: an event envelope (when and how strongly), a motion field, a geometry representation, and a shading response. Independent emitters that merely share a colour do not read as one effect.
  - Every layer must have a named role: silhouette, motion, illumination or residue. A layer without one is removed.
  - Drive everything from normalised lifetime (0 to 1) curves, not scattered time constants.
  - Bloom is the response to bright emission, never the effect's only shape.
  - Volumes: step-length-weighted accumulation with a small start jitter; convert velocity to volume coordinates with the world-size vector.
- **Agent loop**: define the look (layer roles), write source, add complexity one layer at a time.
- **Does not transfer**: The sibling skills it routes to (clouds, precipitation, atmosphere) were not read.

## Sources

- https://iquilezles.org/articles/distfunctions/ , https://iquilezles.org/articles/palettes/ , https://www.tylerxhobbs.com/words/flow-fields
- https://www.reddit.com/r/generative/top/?t=year and https://www.reddit.com/r/shaders/top/?t=year
- Audio-reactive visuals: https://github.com/pygfx/shadertoy
- Audio-reactive visuals: https://www.youtube.com/watch?v=G4wyR-Nxyzo
- Flow fields: https://www.youtube.com/watch?v=na7LuZsW2UM
- Flow fields: https://www.youtube.com/watch?v=MJNy2mdCt20
- Fractals: https://iquilezles.org/articles/distfunctions/
- Fractals: https://iquilezles.org/articles/msetsmooth/
- Generative geometry: https://www.youtube.com/watch?v=4Se0_w0ISYk
- Noise gradients: https://iquilezles.org/articles/palettes/
- Noise gradients: https://www.youtube.com/watch?v=O_qrbJgvPFE
- Ray-marched distance fields: https://www.youtube.com/watch?v=Cp5WWtMoeKg
- Ray-marched distance fields: https://www.youtube.com/watch?v=PGtv-dBi2wE
- Sound: https://en.wikipedia.org/wiki/Generative_music
- **Practice restated from** https://github.com/anthropics/skills (Apache-2.0)
- **Practice restated from** https://github.com/swyxio/skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `glsl.render` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/loop.glsl`) once · search: "Shader and generative", "generative art", "world.render.json"
2. **Fix the look** (write system, palette, seed, loop length, camera (3d), light (3d), texture to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `glsl.render` · world `world_change` · check: Loop seam: `measure.visual` between the first frame and the frame one loop later; the difference must be at the noise floor · search: "creative coding", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `glsl.render` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Flow fields", "Ray-marched distance fields"
4. **Lay out the assembly** (split `src/loop.glsl` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `glsl.render` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build field** on its own branch (its block of `src/loop.glsl`: the field function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: Determinism: two stills at the same time are identical · search: "shader field"
6. **Build colour** on its own branch (its block of `src/loop.glsl`: the colour function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: Determinism: two stills at the same time are identical · search: "shader colour"
7. **Build time** on its own branch (its block of `src/loop.glsl`: the loop timing function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: Determinism: two stills at the same time are identical · search: "shader time"
8. **Assemble** (Assemble by merge below) · ops `glsl.render` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `ffmpeg.run`, `measure.visual` · world `world_change` · check: every item under Checks, legible text included · search: "Shader and generative grade", "Shader and generative sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`field` builds its block of `src/loop.glsl`; `colour` builds its block of `src/loop.glsl`; `time` builds its block of `src/loop.glsl` · merge order: field, then colour, then time; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each function sits between comment fences with a blank line around it; `main` is trunk's; a clash inside one is `take_ours` or `take_theirs` by the loop check. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Flow fields sub-look's values into `src/look.md`, take-b the Ray-marched distance fields values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- Noise functions: https://github.com/ashima/webgl-noise (MIT), the `noise` param of `glsl.render`
- https://github.com/princeton-vl/SEA-RAFT (SEA-RAFT, BSD-3-Clause): the learned optical flow behind `video.flow_raft`
