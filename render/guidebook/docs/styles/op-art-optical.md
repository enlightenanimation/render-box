---
name: op-art-optical
title: Op art optical
description: Regular black and white stripes, checks and rings bent by distortion fields so the picture seems to swell, pulse or vibrate: op art and optical illusion graphics for loops, titles and music.
aliases: op art, optical art, optical illusion art, op-art, moire pattern, stripe warp, checkerboard warp, vibrating pattern, hypnotic pattern, black and white stripes illusion, 欧普艺术, 视错觉艺术, 光效应艺术, trick the eye, eye-bending, eye bending pattern, pulsing stripes, concentric circles, black and white stripes, illusion pattern
not: Noise-ordered dots and thresholds belong to Dither, halftone, ASCII and 1-bit; single-line drawings belong to Plotter and geometric line art.
---

# Op art optical

A strictly regular pattern of black and white, then a smooth field bends it: stripes swell into a bulge, rings pulse, checks twist. The eye supplies the motion; the picture itself is only two colours.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Stripe warp.** Parallel stripes bent by one bulge field so the centre swells towards the viewer. Also called warped stripes, bulging stripes. Route: `glsl.render` > `measure.grade`.
- **Concentric pulse.** Concentric rings whose phase moves outwards at a constant rate; a hypnotic loop. Also called pulsing rings, hypnotic rings. Route: `glsl.render` > `measure.visual`.
- **Checker bulge.** A checkerboard pinched and swollen by two fields; squares shrink to 1/3 at the edges. Also called warped checkerboard, checkerboard illusion. Route: `sandbox.run` > `measure.grade`.
- **Moire overlay.** Two line gratings at a small angle; their interference bands move as one grating turns slowly. Also called moire animation, interference pattern. Route: `glsl.render` > `measure.visual`.
- **Colour vibration.** Stripes of a complementary pair at equal luminance (red and cyan-green) so edges seem to shimmer. Also called vibrating colours, complementary vibration. Route: `sandbox.run` > `measure.grade`.

## What makes it read

1. Two colours, black and white, each 40 to 60% of the frame (luma mean 40 to 60 on `measure.grade`).
2. A periodic pattern (stripes, checks or rings) with a period of 8 to 24 px at 1080, regular to within 1 px outside the distortion.
3. One smooth distortion field (bulge, pinch, twist or wave) bends the pattern; period changes by no more than 3:1 across it.
4. Type, if any, is knocked out of the pattern (pattern inverted inside the letters) or set on a solid plate with a 2 px border, never laid straight over stripes.
5. Motion is a phase shift of the pattern at a constant rate; distortion centres drift slowly; every period divides the loop.
6. Texture is the pattern: `measure.grade` texture edges very high, grain 0.

## Define the look first

- Typeface: geometric sans at heavy weight (Jost or Archivo Black from the library, OFL), used only as a knock-out mask.
- Palette: black #000000 and white #FFFFFF; the colour-vibration sub-look adds one complementary pair at equal luminance.
- Layout: full-frame pattern; one or two distortion centres off-centre; type centred as a mask.
- Motion: phase shift of one period every 12 to 24 frames, constant; distortion centre drifts 5 to 10% of width per loop; loops of 2 to 8 seconds.
- Camera: none.
- Texture: the pattern only; no grain, no blur (anti-alias only).

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Voronoi cells in a page (d3-delaunay)

For cellular op art, make `d3.Delaunay.from(points).voronoi([0, 0, width,
height])` from a seeded grid with a small jitter and fill alternate cells black and white, or shrink each
`cellPolygon(i)` toward its centre by an amount that follows a wave over `t`, so the field pulses. Fixed seeds keep
every frame the same cells.

### Grade and finish

- **Contrast:** Pure black on pure white; 21:1.
- **Palette and saturation:** Two colours; saturation 0.
- **Texture and order:** Edges at their highest of any style; grain 0.
- **Measure:** `measure.grade`: palette colours 2 to 4 (anti-alias steps), saturation mean under 3, luma mean 40 to 60, texture edges 15 or more, grain under 1.
- **Apply with:** `glsl.render`, `sandbox.run` (numpy), `web.capture`.

### Sound

- **Palette:** Hypnotic: pulses, drones, sine tones with slow beating, minimal techno.
- **Tempo and rhythm:** Pulse locked to the pattern phase: one period a beat at 100 to 130 bpm.
- **Mix and effects:** Sub-bass pulse and a high sine; stereo width slowly modulated. -14 LUFS.
- **Made with:** `sound.design`, `music.beats`, `mix.build`.

### Operations and skills used today

`glsl.render`, `sandbox.run` (numpy, Pillow), `web.capture`, `measure.grade`, `measure.visual`, `measure.text_match`, `media.transcode`; library fonts (`library_search` kind font); skills `render-box-glsl`, `render-box-seamless-loop-and-generative-artwork`, `render-box-pages`.

### Worked source

A first-test source for this style is in `examples/common/grid/op-art-optical/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Op art optical",
  "checks": [
    "no text is clipped or overlapping",
    "the text read back equals the headline",
    "measure.grade readings inside the page's ranges"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/draw.py"
  },
  "sources": [
    "src/draw.py",
    "src/look.json",
    "src/brief.json"
  ]
}
```

- `src/draw.py`: the program in `examples/common/grid/op-art-optical/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

30 or 60 fps, on ones; nothing eases. The pattern's phase advances by a fixed fraction of a period each frame so one period passes in 12 to 24 frames; distortion centres move on slow sine paths whose periods divide the loop. The last frame equals the first.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Use abstract geometric forms chosen to create an optical effect. | `sandbox.run`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Camera: none. | `media.transcode`, `measure.visual`, `glsl.render`, `sandbox.run` | `measure.visual`: first and last frames of a loop match (`measure.visual`) |
| `sound` | Tempo and rhythm: Pulse locked to the pattern phase: one period a beat at 100 to 130 bpm. | `sound.design`, `music.beats`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | Contrast: Pure black on pure white; 21:1. | `media.verify`, `measure.grade`, `glsl.render`, `sandbox.run` | `media.verify`: `media.verify` reports the declared size and frames |

## Loop

**Look brief.** Op art optical adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes op art optical look right"}`; `docs_list {q: "what goes wrong with op art optical"}`; `docs_list {q: "how do I check op art optical is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: a solid plate in the ground colour behind the words, one letter height clear of rings or stripes.
- `measure.grade`: saturation mean under 3, luma mean 40 to 60, texture edges 15 or more.
- Loop: `measure.visual` of the last frame against the first is near zero.
- Period regularity outside the distortion within 1 px (`sandbox.run`, autocorrelation of one row).
- tesseract in `sandbox.run` reads the knocked-out words (`measure.text_match` scores a picture against a described subject and reads no letters).

Common failures:
- Grey mush from too fine a period: keep the period 8 px or more at 1080.
- Text laid over the pattern: invert the pattern inside the glyph mask, or set it on a plate.
- Loop seam: make the phase advance a whole number of periods per loop.

## Not available yet

- A period-regularity reading as an operation (today: autocorrelation in `sandbox.run`).

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Op_art
- https://en.wikipedia.org/wiki/Moir%C3%A9_pattern

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Op art optical", "op art", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: `measure.grade`: saturation mean under 3, luma mean 40 to 60, texture edges 15 or more · search: "optical art", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Stripe warp", "Concentric pulse"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/field.py`, `src/layers/warp.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build field** on its own branch (`src/layers/field.py`: the base stripe or ring field; rendered alone with the trunk's op and params) · ops `sandbox.run`, `glsl.render` · world `world_branch`, `world_change` · check: Loop: `measure.visual` of the last frame against the first is near zero · search: "op art optical field"
6. **Build warp** on its own branch (`src/layers/warp.py`: the warp function; rendered alone with the trunk's op and params) · ops `sandbox.run`, `glsl.render` · world `world_branch`, `world_change` · check: Loop: `measure.visual` of the last frame against the first is near zero · search: "op art optical warp"
7. **Build type** on its own branch (`src/layers/type.py`: any type; rendered alone with the trunk's op and params) · ops `sandbox.run`, `glsl.render` · world `world_branch`, `world_change` · check: Loop: `measure.visual` of the last frame against the first is near zero · search: "op art optical type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.visual`, `measure.grade`, `media.transcode` · world `world_change` · check: every item under Checks, legible text included · search: "Op art optical grade", "Op art optical sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`field` builds `src/layers/field.py`; `warp` builds `src/layers/warp.py`; `type` builds `src/layers/type.py` · merge order: field, then warp, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: stripe frequency and the two colours are trunk's `src/look.json`; a clash in `src/draw.py` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Stripe warp sub-look's values into `src/look.json`, take-b the Concentric pulse values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/d3/d3-delaunay (d3-delaunay, ISC: Voronoi cells, inside D3 7)

## Exact tilings (Tactile-JS)

For a periodic tiling, load `vendor/tactile.js` in a `type=module` script of a `web.capture` page: `new IsohedralTiling(tilingTypes[k])`, shape it with `setParameters` and its edge shapes, and fill the frame with `fillRegionBounds`. Every tile is exact, so there is no gap or overlap (checked: one tile's area times its aspects equals the period cell for all 81 types, within 4e-12). Animate the parameters from the seek time for a morphing pattern. Source: https://github.com/isohedral/tactile-js (BSD-3-Clause).
