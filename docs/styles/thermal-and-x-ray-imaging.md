---
name: thermal-and-x-ray-imaging
title: Thermal and X-ray imaging
description: Pictures that show heat or density instead of light: a thermal camera's ironbow ramp from black through purple and red to yellow-white with a temperature scale and readout, a low-resolution sensor at 9 Hz, or an X-ray's inverted grey.
aliases: thermal camera, thermal imaging, heat vision, infrared heat map, ironbow, flir look, heat signature, x-ray look, xray look, radiograph, night vision, image intensifier, predator vision, 热成像, 红外热像, X光效果, 夜视, heat camera, thermal, heat map look
not: A two-ink gradient map is the Duotone sub-look of Limited palette and noir; reflected infrared with pink trees is Infrared false-colour photo.
---

# Thermal and X-ray imaging

An instrument's picture: the value of each pixel is a measured quantity (temperature, density, amplified starlight) mapped through a fixed colour ramp, at the instrument's own resolution and frame rate, with the instrument's overlay. The ramp has five to seven stops and runs monotonically in lightness, so hot is always brighter.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Ironbow thermal.** Seven-stop ramp #000004, #320A5E, #781C6D, #BB3754, #ED6925, #FBB61A, #FCFFA4; sensor 160x120 or 320x240 upscaled smoothly; 9 Hz updates in a 24 fps clip; scale bar and spot readout. Also called iron palette, heat camera colours. Route: temperature field > sandbox.run (ramp, hold, overlay) > measure.grade.
- **White-hot monochrome.** Grey only, hot white (or black in black-hot); saturation under 2; crosshair and range numbers in white. Also called white hot, black hot. Route: temperature field > sandbox.run (grey ramp, overlay) > measure.grade.
- **Rainbow scientific heat map.** Blue to cyan to green to yellow to red ramp; isotherm lines every 2 degrees; legend with numbers. Also called rainbow thermal, jet colour map. Route: temperature field > sandbox.run (ramp, contour lines) > measure.grade.
- **X-ray radiograph.** Inverted grey: dense parts white, air black; slight blue cast (blue minus green +3 to +6); soft edges; a film-edge label. Also called xray film, skeleton x-ray. Route: density render (Blender emission by thickness, or a mask) > sandbox.run (invert, blue tint) > measure.grade.
- **Night-vision green.** Phosphor green #39FF14 to black ramp, round vignette of a tube, heavy sparkle noise 6 to 10, bright lights blooming. Also called night vision goggles, nvg look. Route: footage or render > sandbox.run (green ramp, vignette, noise) > measure.grade.

## What makes it read

1. Every pixel lies on one ramp of five to seven stops, monotonic in lightness; hot is brighter.
2. Saturation mean 55 to 100 for colour ramps (the ramp is saturated through its middle).
3. The picture is soft: a small sensor upscaled, `texture.edges` 0 to 3, except the overlay.
4. The sensor updates at 9 Hz (export class) or 30 Hz: in a 24 fps clip at 9 Hz, 50 to 75 % of frames repeat the one before.
5. Many in-between colours along the ramp: `palette.colours` 12 or more (a two-ink duotone has far fewer distinct stops).
6. An instrument overlay: a scale bar with the ramp, a spot readout in a monospaced face, a crosshair.

## Define the look first

- Ramp: ironbow #000004, #320A5E, #781C6D, #BB3754, #ED6925, #FBB61A, #FCFFA4 (matplotlib's inferno stops, BSD licence).
- Field: a temperature value per pixel from the scene: warm bodies and devices 0.6 to 1.0, surroundings 0.1 to 0.3.
- Sensor: 160x90 or 320x180 for 16:9, upscaled bilinear; noise 1.5 %.
- Rate: updates at 9 Hz inside 24 fps.
- Type: monospaced white numbers, 12 to 16 px at 480 p height, top right readout.
- Overlay: a vertical scale bar on the right, a crosshair at the measured spot.
- Motion: slow handheld drift; hot things moving.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### From a render

1. Render a temperature pass: in Blender give each object an Emission strength equal to its temperature and render with no lights, or write an AOV `temperature` (Cycles). Unrun on this Mac: farm case `blender.render` smoke case with an emission-only scene.
2. Or build the field in numpy (blurred masks per object), as the worked take does.

### Any field to the instrument picture

1. In `sandbox.run`: downsample to the sensor size, upscale bilinear, add noise seeded per sensor tick (a repeated frame repeats its noise), map through the ramp with linear interpolation between stops.
2. Draw the overlay in Pillow after the ramp: scale bar, crosshair, readout.
3. Hold: for frame i at 24 fps use the field of time floor(i/24*9)/9.
4. On footage: luma or `video.depth` stands in for heat; `pseudocolor` or `lut1d` in FFmpeg inside `sandbox.run`.

### Grade and finish

- **View transform:** None: the ramp is the picture.
- **Contrast:** Stretch the field to the scene's range so the ramp is used end to end.
- **Palette and saturation:** Saturation mean 55 or more for colour ramps; under 2 for white-hot and X-ray.
- **Texture and order:** Field, downsample, noise, ramp, overlay.
- **Measure:** `measure.grade` saturation, `palette.colours`, `texture.edges`; held share from frame differences.
- **Apply with:** `sandbox.run`, `glsl.render`, `video.depth`, `image.segment`, `measure.grade`.

### Sound

- **Palette:** Electronic hum, beeps of a device, a low drone; radio chatter for a surveillance feel.
- **Tempo and rhythm:** Free; beeps at 1 Hz.
- **Mix and effects:** Dry, narrow, band-limited voice (300 Hz to 3 kHz); -16 LUFS.
- **Made with:** `sound.design`, `audio.fx`, `mix.build`.

### Operations and skills used today

`sandbox.run`, `glsl.render`, `blender.render`, `video.depth`, `image.segment`, `video.segment`, `measure.grade`, `video.frames`, `media.verify`.

### Worked source

`examples/common/grid/thermal-and-x-ray-imaging/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Thermal and X-ray imaging look, judged against this page's values.",
  "style": "Thermal and X-ray imaging",
  "checks": [
    "Every pixel lies on one ramp of five to seven stops, monotonic in lightness; hot is brighter",
    "Saturation mean 55 to 100 for colour ramps (the ramp is saturated through its middle)",
    "The picture is soft: a small sensor upscaled, texture.edges 0 to 3, except the overlay"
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

Slow drift as from a handheld device; subjects move, the camera barely does. At 9 Hz the picture steps: in 24 fps, two or three repeats of each sensor frame.

## Production

This style follows the `vfx-shot` production pipeline (lead skill `render-box-vfx-shot-on-footage`). The stages below change in this style; the rest run as that pipeline says: `breakdown`, `capture`, `turnover`, `previs`, `matchmove`, `prep`, `lighting`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `assets-anim` | Motion: slow handheld drift; hot things moving. | as the base stage | `measure.motion`: the exported camera or pose curve file (render.motion.v1) passes its jerk and limit blockers |
| `comp` | Decide the physics imitated: emitted heat or transmitted X-rays. | `sandbox.run`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `delivery` | Add sensor noise and low resolution, and label it as a rendering. | `measure.xray`, `thermal.register`, `measure.visual`, `measure.grade` | `measure.visual`: `measure.visual` shows noise but stable structure between frames |

No stage of this pipeline takes: Tempo and rhythm: Free; beeps at 1 Hz. (`theme-tempo` in the studio pipeline); Palette: Electronic hum, beeps of a device, a low drone; radio chatter for a surveillance ... (`score-sfx` in the studio pipeline); Mix and effects: Dry, narrow, band-limited voice (300 Hz to 3 kHz); -16 LUFS. (`mix` in the studio pipeline).

## Loop

**Look brief.** Thermal and X-ray imaging adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes thermal and x-ray imaging look right"}`; `docs_list {q: "what goes wrong with thermal and x-ray imaging"}`; `docs_list {q: "how do I check thermal and x-ray imaging is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Saturation mean 55 to 100 (take: 83.0); `palette.colours` 12 or more (take: 63); edges 0 to 3 (take: 0.8).
- Held frames 50 to 75 % in a 24 fps clip at 9 Hz (take: 65 %; the duotone neighbour 0 %).
- Common failures: (1) noise redrawn every frame breaks the 9 Hz hold: seed it by sensor tick; (2) the ramp is applied to a sharp full-resolution render and looks like a filter: downsample first; (3) the overlay is mapped through the ramp: draw it after; (4) edges over 3 from the overlay: read edges on the thermal field before the overlay (type, boxes, crosshair) is drawn; the overlay's own edges are not the field's; (5) edges over 3 on the field itself: a smaller sensor (downsample further before the ramp); sharp outlines in the scene survive a mild downsample.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Limited palette and noir, was drawn by the same program from its own page's defaults (Duotone #14213D to #FCA311).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | sat_mean 83.04, colours 63, edges 0.76 | sat_mean | 13.84 |
| Title and logo sting | yes | sat_mean 83.03, colours 65, edges 0.78, holds 0.65 | sat_mean, holds | 13.88 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A temperature or thickness pass preset for `blender.render`.
- A held-frame reading in an operation (script today).

Not verified for this page:

- Thermal sensor sizes and the 9 Hz rate are common export-class values, not read from one product's sheet.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Thermography
- https://en.wikipedia.org/wiki/Thermographic_camera
- https://en.wikipedia.org/wiki/Radiography
- https://en.wikipedia.org/wiki/Night-vision_device
- https://matplotlib.org/stable/users/explain/colors/colormaps.html
- https://ffmpeg.org/ffmpeg-filters.html#pseudocolor

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Thermal and X-ray imaging", "thermal camera", "world.render.json"
2. **Fix the look** (write ramp, field, sensor, rate, type, overlay, motion to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Saturation mean 55 to 100 (take: 83.0); `palette.colours` 12 or more (take: 63); edges 0 to 3 (take: 0.8) · search: "thermal imaging", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Ironbow thermal", "X-ray radiograph"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/field.py`, `src/stages/map.py`, `src/stages/hud.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build field** on its own branch (`src/stages/field.py`: the temperature or density field; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment`, `video.depth` · world `world_branch`, `world_change` · check: Held frames 50 to 75 % in a 24 fps clip at 9 Hz (take: 65 %; the duotone neighbour 0 %) · search: "thermal field"
6. **Build map** on its own branch (`src/stages/map.py`: the colour map; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment`, `video.depth` · world `world_branch`, `world_change` · check: Held frames 50 to 75 % in a 24 fps clip at 9 Hz (take: 65 %; the duotone neighbour 0 %) · search: "thermal map"
7. **Build hud** on its own branch (`src/stages/hud.py`: scale bar and readout; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment`, `video.depth` · world `world_branch`, `world_change` · check: Held frames 50 to 75 % in a 24 fps clip at 9 Hz (take: 65 %; the duotone neighbour 0 %) · search: "thermal hud"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "Thermal and X-ray imaging grade", "Thermal and X-ray imaging sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`field` builds `src/stages/field.py`; `map` builds `src/stages/map.py`; `hud` builds `src/stages/hud.py` · merge order: field, then map, then hud; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the scale range is trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Ironbow thermal sub-look's values into `src/look.json`, take-b the X-ray radiograph values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
