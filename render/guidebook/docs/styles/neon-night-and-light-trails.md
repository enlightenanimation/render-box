---
name: neon-night-and-light-trails
title: Neon night and light trails
description: Long-exposure night photography: an almost black frame crossed by thin, saturated streaks of light from moving cars and lamps, with bloom and wet reflections below; everything static is dark.
aliases: long exposure, long exposure night, light trails, car light trails, light streaks, light painting, slow shutter, night photography, streaking lights, traffic trails, 长曝光, 光轨, 车流光轨, neon signs, glowing signs, night city, neon lights, cyberpunk city
not: Neon on a purple ground with a grid and sunset bands is Retro 80s and 90s broadcast; a lit night street with signs is the Night city and neon sub-look of Photoreal 3D.
---

# Neon night and light trails

The camera's shutter stays open while lights move, so each moving light becomes a continuous line and everything that holds still and unlit stays dark. The frame is mostly near-black; a few per cent of it are saturated magenta, cyan and amber streaks with white cores and soft bloom, doubled by reflections on wet ground.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Traffic trails.** White headlight trails one way, red tail-light trails the other, in curves following the road; city silhouette at luma under 0.1. Also called highway light trails, red and white trails. Route: blender.render (emissive moving lights, long shutter) or sandbox.run (accumulate) > measure.grade.
- **Light painting.** One or two hand-drawn light strokes with uneven width, a figure ghosted or absent, black ground. Also called light drawing, drawing with light. Route: svg.strokes or sandbox.run (accumulate a moving point) > measure.grade.
- **Star trails.** Concentric arcs about the pole, thin and white to blue, over a dark landscape silhouette. Also called circular star trails, night sky rotation. Route: sandbox.run (accumulate rotating points) > measure.grade.
- **Neon reflections in rain.** Streaks doubled below a horizon at 30 to 40 % strength, stretched vertically 2 to 4 times, ripples breaking them. Also called wet street reflections, rain reflections. Route: blender.render (glossy wet ground) or sandbox.run (mirror, vertical blur) > measure.grade.
- **Steel wool spin.** A sphere or circle of orange sparks with radial streaks, ground lit orange, everything else black. Also called spark circle, sparks photography. Route: sandbox.run (particles accumulated) > measure.grade.

## What makes it read

1. The frame is dark: luma mean 2 to 14, black point 0 to 3.
2. Contrast measured between the 10th and 90th percentiles is low (0 to 15) because the lights cover under 10 % of the frame.
3. The lights are saturated: saturation 95th percentile 70 or more.
4. Every moving light is a continuous line, never a dotted sequence.
5. Lights have a white core and a coloured bloom 3 to 6 px wide.
6. Fine sensor noise is present: `texture.grain` 0.8 to 3.

## Define the look first

- Palette: ground #05060A, silhouettes #0B1020, streaks #FF2E88, #19E3FF, #FFB23F with white cores.
- Light: no fill; only the moving lights and a few fixed lamps.
- Exposure: the trail length is the exposure window: 2 to 30 seconds of motion in one frame.
- Lens: 24 to 35 mm, on a tripod: static things stay sharp.
- Type: thin sans in one streak colour, with the same bloom.
- Motion: in video, trails grow along their path (a moving window of accumulation).
- Texture: noise 1.5 %; bloom radius 3 px.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### Cycles route

1. Emissive spheres or strips moving along curves; camera motion blur with shutter 1 frame and a long frame time, or render many frames and accumulate.
2. Compositor Glare (Fog Glow) for bloom; ground with roughness 0.05 to 0.2 for reflections. Unrun on this Mac: farm case `blender.render` smoke case with an emission-only moving-light scene.

### Accumulation in a script

1. In `sandbox.run`: draw each light's position at many sub-steps and take the maximum (lighten blend), or in FFmpeg `tmix` / `lagfun` over the frames of a clip.
2. Bloom: Gaussian blur 3 px added at 1.6 times the colour; core in white at 0.9.
3. Reflection: mirror the streak layer below the horizon at 35 %, blur vertically.

### Grade and finish

- **View transform:** AgX or Standard with highlights allowed to clip in the cores.
- **Contrast:** Ground near black; only the streaks rise.
- **Palette and saturation:** Saturation 95th percentile 70 or more.
- **Texture and order:** Accumulate, bloom, reflections, then noise.
- **Measure:** `measure.grade` luma mean, black point, contrast, saturation p95, grain.
- **Apply with:** `blender.render`, `sandbox.run`, `glsl.render`, `measure.grade`.

### Sound

- **Palette:** Synth pads, a pulsing bass, passing car whooshes, rain.
- **Tempo and rhythm:** 90 to 110 bpm, or free with whooshes timed to streaks.
- **Mix and effects:** Wide, long reverb, whooshes panned with the light; -14 to -16 LUFS.
- **Made with:** `music.midi` + `music.render`, `sound.design`, `foley.events`, `mix.build`.

### Operations and skills used today

`blender.render`, `sandbox.run`, `glsl.render`, `svg.strokes`, `video.frames`, `measure.grade`, `media.verify`.

### Worked source

`examples/common/grid/neon-night-and-light-trails/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Neon night and light trails look, judged against this page's values.",
  "style": "Neon night and light trails",
  "checks": [
    "The frame is dark: luma mean 2 to 14, black point 0 to 3",
    "Contrast measured between the 10th and 90th percentiles is low (0 to 15) because the lights cover under 10 % of the frame",
    "The lights are saturated: saturation 95th percentile 70 or more"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/take.py",
    "outputs": "declared",
    "paths": [
      "out/still.png"
    ]
  },
  "sources": [
    "src/look.json",
    "src/brief.json",
    "src/take.py"
  ]
}
```

- `src/look.json`: this page's values (copy of the worked source's).
- `src/brief.json`: `{"kind": "packshot", "words": "NOVA", "sub": "cold brew, 250 ml"}`; `kind: sting` writes 24 frames instead.
- `src/take.py`: the shared drawing program.

**Pull.** `sandbox.run` writes `out/still.png` (or `out/f00.png` to `out/f23.png`).
**Judge first.** `measure.grade` on the still (or the middle frame), then the scripted readings for what the grade does not read.

## Motion

Trails grow along their path and fade from the tail; the camera is locked or moves very slowly. 24 to 30 fps, no held frames.

## Production

This style follows the `vfx-shot` production pipeline (lead skill `render-box-vfx-shot-on-footage`). The stages below change in this style; the rest run as that pipeline says: `breakdown`, `capture`, `turnover`, `previs`, `prep`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `matchmove` | Lens: 24 to 35 mm, on a tripod: static things stay sharp. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `assets-anim` | Shape tubes with distance functions, rounding them by subtracting a constant. | as the base stage | `blender.check`: closed meshes, applied scale and no missing textures |
| `lighting` | Keep the scene dark and let tubes in frame be the real key light, close enough to expose. | `blender.render` | `measure.grade`: `measure.grade` luma mean, black point, contrast, saturation p95, grain. |
| `comp` | Wet the ground so signs bounce back: mirror reflections for one-plane puddles, screen-space for broad wet ground. | `sandbox.run`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `delivery` | Encode at a high bitrate (`media.transcode`). | `media.transcode`, `measure.grade`, `blender.render`, `sandbox.run` | `measure.grade`: median luminance stays low while cores clip only inside tubes (`measure.grade`) |

No stage of this pipeline takes: Tempo and rhythm: 90 to 110 bpm, or free with whooshes timed to streaks. (`theme-tempo` in the studio pipeline); Palette: Synth pads, a pulsing bass, passing car whooshes, rain. (`score-sfx` in the studio pipeline); Mix and effects: Wide, long reverb, whooshes panned with the light; -14 to -16 LUFS. (`mix` in the studio pipeline).

## Loop

**Look brief.** Neon night and light trails adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes neon night and light trails look right"}`; `docs_list {q: "what goes wrong with neon night and light trails"}`; `docs_list {q: "how do I check neon night and light trails is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: tube letters on a dark plate a letter height wide; trails pass behind the words, never through them.
- Luma mean 2 to 14 (take: 5.5); black point 0 to 3 (0.8); contrast 0 to 15 (7.1); saturation p95 70 or more (72.4); grain 0.8 to 3 (1.6).
- The retro neighbour fails contrast (34.8) and grain (0).
- Common failures: (1) the white point is used to test the lights and fails: lights under 1 % of the frame do not reach the 99th percentile; read saturation p95 and look at the streaks; (2) dotted trails from too few sub-steps: sample at least one step per pixel of travel; (3) a lifted ground: keep the mean under 14; (4) saturation p95 under 70: colour the streaks (more chroma, bloom in the streak's own colour); white lights (a white rim, a white sign) carry no colour, so tint them toward a streak colour; more bloom adds white, so p95 falls and the black point rises as bloom grows; (5) contrast over 15 or a mean over 14 from a large lit subject: draw it as light outlines, wide enough that the lights hold 5 % of the frame or more (below that p95 reads the dark ground), and keep its fills dark; dimming lowers the lights with the ground.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Retro 80s and 90s broadcast, was drawn by the same program from its own page's defaults (ground #12002B, sunset bands, cyan grid).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | luma_mean 5.47, black_point 0.81, sat_p95 72.41, contrast 7.07, grain 1.55 | contrast, grain | 7.46 |
| Title and logo sting | yes | luma_mean 6.33, black_point 0.81, sat_p95 75.44, contrast 9.84, grain 1.54 | contrast, grain | 7.82 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- An accumulation operation over a clip (script today).
- A reading of streak continuity.

Not verified for this page:

- The Blender long-shutter route has not been rendered.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Long-exposure_photography
- https://en.wikipedia.org/wiki/Light_painting
- https://en.wikipedia.org/wiki/Star_trail
- https://ffmpeg.org/ffmpeg-filters.html#lagfun
- https://ffmpeg.org/ffmpeg-filters.html#tmix

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Neon night and light trails", "long exposure", "world.render.json"
2. **Fix the look** (write palette, light, exposure, lens, type, motion, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Luma mean 2 to 14 (take: 5.5); black point 0 to 3 (0.8); contrast 0 to 15 (7.1); saturation p95 70 or more (72.4); grain 0.8 to 3 (1.6) · search: "long exposure night", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Traffic trails", "Neon reflections in rain"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/plate.py`, `src/stages/trails.py`, `src/stages/bloom.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build plate** on its own branch (`src/stages/plate.py`: the night plate; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.strokes` · world `world_branch`, `world_change` · check: The retro neighbour fails contrast (34.8) and grain (0) · search: "neon night plate"
6. **Build trails** on its own branch (`src/stages/trails.py`: the accumulated trails; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.strokes` · world `world_branch`, `world_change` · check: The retro neighbour fails contrast (34.8) and grain (0) · search: "neon night trails"
7. **Build bloom** on its own branch (`src/stages/bloom.py`: bloom and grade; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.strokes` · world `world_branch`, `world_change` · check: The retro neighbour fails contrast (34.8) and grain (0) · search: "neon night bloom"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "Neon night and light trails grade", "Neon night and light trails sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`plate` builds `src/stages/plate.py`; `trails` builds `src/stages/trails.py`; `bloom` builds `src/stages/bloom.py` · merge order: plate, then trails, then bloom; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: exposure count and trail colour are trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Traffic trails sub-look's values into `src/look.json`, take-b the Neon reflections in rain values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
