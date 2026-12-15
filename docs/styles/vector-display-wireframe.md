---
name: vector-display-wireframe
title: Vector display wireframe
description: The look of a vector monitor: thin glowing lines of one phosphor colour drawn on pure black, no filled areas, a soft halo around each line and a fading afterglow when things move.
aliases: vector display, vector monitor, vector graphics game look, phosphor lines, glowing wireframe, green phosphor, oscilloscope art, battlezone look, asteroids look, vectrex style, line glow on black, 矢量显示器, 荧光线框, radar screen, oscilloscope, asteroids arcade, glowing lines, green lines on black
not: Dark lines on paper drawn by a pen are Plotter and geometric line art; scanlines, raster bleed and tape faults are Glitch, CRT and Y2K screen.
---

# Vector display wireframe

A vector monitor moves its beam along lines instead of scanning rows, so the picture is only lines: thin, bright, one colour, on black that is truly black. Lines glow, crossings are brighter, and a moving shape leaves a short afterglow as the phosphor fades.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Green phosphor.** Lines #39FF7A on #000000, halo 45 % at 2 px, persistence 0.6 a frame. Also called p1 phosphor, green vector lines. Route: svg.render or sandbox.run > glsl.render (glow, persistence) > measure.grade.
- **White-blue arcade.** Lines #DDE8FF with a blue halo #4F7BFF, brighter dots at line ends, 60 fps. Also called arcade vector, white vector lines. Route: svg.render > glsl.render > measure.grade.
- **Colour vector.** Three to five line colours, each saturated, never mixed in one line; black ground. Also called multicolour vector, rainbow vector lines. Route: svg.render > glsl.render > measure.grade.
- **Oscilloscope music.** One continuous green trace driven by stereo audio as x and y; Lissajous figures; brightness by beam speed. Also called xy scope art, lissajous. Route: music.render > sandbox.run (x y trace) > measure.grade.
- **Radar sweep.** Circular grid, a rotating sweep line, blips that fade over one turn; one green. Also called radar screen, ppi scope. Route: sandbox.run or glsl.render > measure.grade.

## What makes it read

1. Black is black: black point 0 to 1, luma mean 0 to 8.
2. Only lines: `texture.edges` 2 to 12 %, and no filled area larger than the line's halo.
3. One saturated colour: saturation 95th percentile 60 or more, every lit pixel within 10 degrees of one hue.
4. Lines 1 to 2 px with a halo of 2 to 3 px at 35 to 50 %.
5. Crossings and line ends are brighter than line middles.
6. Movement leaves an afterglow that fades by 40 % a frame.

## Define the look first

- Palette: #000000 ground, one phosphor #39FF7A (or #DDE8FF white-blue).
- Line: 1 px core, halo Gaussian 2.2 px at 45 %.
- Geometry: wireframes of 3D objects with hidden lines removed or kept; type as single-stroke lines.
- Type: single-stroke vector letters (Hershey fonts), never filled glyphs.
- Motion: 30 to 60 fps; rotation of wireframes, fly-throughs of grids.
- Persistence: 0.6 of the last frame added under the new one.
- Texture: a little beam jitter, noise 0.5 %.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### Lines from 3D

1. `blender.lineart_svg` writes the visible edges of a scene as SVG; or project a mesh's edges in numpy in `sandbox.run`.
2. `svg.render` or Pillow draws them 1 px on black.

### Glow and persistence

1. `glsl.render`: sample the line layer, add a blurred copy at 0.45, mix with last frame times 0.6.
2. Or in `sandbox.run`: Gaussian blur 2.2 px, add; FFmpeg `lagfun=decay=0.6` gives the afterglow on a clip.

### Grade and finish

- **View transform:** None.
- **Contrast:** Ground at 0; lines at full value.
- **Palette and saturation:** One hue; saturation p95 60 or more.
- **Texture and order:** Lines, halo, persistence, a little noise.
- **Measure:** `measure.grade` luma mean, black point, edges, saturation p95.
- **Apply with:** `blender.lineart_svg`, `svg.render`, `svg.strokes`, `glsl.render`, `sandbox.run`, `measure.grade`.

### Sound

- **Palette:** Square and saw waves, simple arcade effects, a low hum of the monitor.
- **Tempo and rhythm:** 120 to 140 bpm, or arcade bleeps on events.
- **Mix and effects:** Mono or narrow, little reverb; -16 LUFS.
- **Made with:** `sound.patch`, `music.midi` + `music.render`, `mix.build`.

### Operations and skills used today

`blender.lineart_svg`, `svg.render`, `svg.strokes`, `glsl.render`, `sandbox.run`, `web.capture`, `measure.grade`, `video.frames`, `media.verify`.

### Worked source

`examples/common/grid/vector-display-wireframe/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Vector display wireframe look, judged against this page's values.",
  "style": "Vector display wireframe",
  "checks": [
    "Black is black: black point 0 to 1, luma mean 0 to 8",
    "Only lines: texture.edges 2 to 12 %, and no filled area larger than the line's halo",
    "One saturated colour: saturation 95th percentile 60 or more, every lit pixel within 10 degrees of one hue"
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

Smooth and fast: 30 to 60 fps, wireframes rotate and fly; every move leaves a short afterglow. No held frames.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Set draw speed and transit speed for the beam. | `sandbox.run`, `measure.visual`, `measure.layout` | `measure.visual`: `measure.visual` after transcode keeps lines within tolerance |
| `animation` | Use a stroke font and animate draw-on from a seed. | as the base stage | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `sound` | Tempo and rhythm: 120 to 140 bpm, or arcade bleeps on events. | `sound.patch`, `music.midi`, `music.render`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | Encode at high bitrate so lines survive (`media.transcode`). | `media.transcode`, `measure.grade`, `blender.lineart_svg`, `svg.render` | `measure.grade`: background pixels stay near black (`measure.grade`) |

## Loop

**Look brief.** Vector display wireframe adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes vector display wireframe look right"}`; `docs_list {q: "what goes wrong with vector display wireframe"}`; `docs_list {q: "how do I check vector display wireframe is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Luma mean 0 to 8 (take: 2.1); black point 0 to 1 (0.0); edges 2 to 12 (3.2); saturation p95 60 or more (80.0).
- The plotter neighbour fails luma mean, saturation and black point (paper ground).
- Common failures: (1) filled glyphs from an ordinary font: use single-stroke letters; (2) a grey ground from a halo blurred too wide: keep the halo at 2 to 3 px; (3) several hues mixed in one line by anti-aliasing over colour: draw each colour on its own layer.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Plotter and geometric line art, was drawn by the same program from its own page's defaults (ink #1A1A1A on paper #F3EFE4).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | luma_mean 2.14, edges 3.21, sat_p95 80.0, black_point 0.0 | luma_mean, sat_p95, black_point | 10.37 |
| Title and logo sting | yes | luma_mean 2.05, edges 3.05, sat_p95 79.41, black_point 0.0 | luma_mean, sat_p95, black_point | 10.36 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A Hershey single-stroke font in the image (to add; public domain).
- A persistence filter as an operation (script or `lagfun` today).

Not verified for this page:

- The worked take draws text with Pillow's default filled face, not single-stroke letters.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Vector_monitor
- https://en.wikipedia.org/wiki/Hershey_fonts
- https://en.wikipedia.org/wiki/Plan_position_indicator
- https://ffmpeg.org/ffmpeg-filters.html#lagfun
- Oscilloscope music: https://en.wikipedia.org/wiki/Lissajous_curve

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Vector display wireframe", "vector display", "world.render.json"
2. **Fix the look** (write palette, line, geometry, type, motion, persistence, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Luma mean 0 to 8 (take: 2.1); black point 0 to 1 (0.0); edges 2 to 12 (3.2); saturation p95 60 or more (80.0) · search: "vector monitor", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Green phosphor", "Colour vector"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/lines.py`, `src/stages/beam.py`, `src/stages/glow.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build lines** on its own branch (`src/stages/lines.py`: the vector lines; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.strokes` · world `world_branch`, `world_change` · check: The plotter neighbour fails luma mean, saturation and black point (paper ground) · search: "vector display wireframe lines"
6. **Build beam** on its own branch (`src/stages/beam.py`: beam width and brightness; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.strokes` · world `world_branch`, `world_change` · check: The plotter neighbour fails luma mean, saturation and black point (paper ground) · search: "vector display wireframe beam"
7. **Build glow** on its own branch (`src/stages/glow.py`: glow and persistence; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.strokes` · world `world_branch`, `world_change` · check: The plotter neighbour fails luma mean, saturation and black point (paper ground) · search: "vector display wireframe glow"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "Vector display wireframe grade", "Vector display wireframe sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`lines` builds `src/stages/lines.py`; `beam` builds `src/stages/beam.py`; `glow` builds `src/stages/glow.py` · merge order: lines, then beam, then glow; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: phosphor colour is trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Green phosphor sub-look's values into `src/look.json`, take-b the Colour vector values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
