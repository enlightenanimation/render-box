---
name: bauhaus-geometric
title: Bauhaus geometric
description: Compositions of circles, squares, triangles and thick bars in red, yellow, blue and black on off-white, with geometric sans type: the Bauhaus and De Stijl look of primary shapes and mechanical motion.
aliases: bauhaus, bauhaus style, bauhaus poster, de stijl, primary colours geometric, primary shapes, circle square triangle, geometric modernism, constructive geometry, primary colour composition, 包豪斯, 包豪斯风格, 风格派, primary colours, primary colors, circles squares and triangles, geometric shapes
not: Free-form illustration and figures belong to Flat vector; diagonal agitprop posters belong to Constructivist poster.
---

# Bauhaus geometric

Only three shapes, three primaries and black, on a warm off-white. Shapes are large, overlap at right angles and move like machine parts: in quarter turns and straight slides.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Bauhaus poster.** A large circle and a bar crossing, lower-case title in black, three primaries each about 15% of the frame. Also called bauhaus exhibition poster, primary shapes poster. Route: `svg.render` > `image.palette_lock`.
- **Neoplastic grid.** Only horizontal and vertical black lines 2% thick, cells filled with one primary or left white; no circles or triangles. Also called de stijl grid, primary colour grid, black line grid with primary blocks. Route: `svg.render` > `image.palette_lock`.
- **Primitive-built mascot.** A character made of a circle head, rectangle body and triangle limbs that assemble in quarter turns. Also called geometric character, shape built mascot. Route: `svg.render` > `web.capture`.
- **Universal lower-case type.** Lower-case geometric sans only, set with thick bars and one circle; words read left to right or up at 90 degrees. Also called bauhaus typography, lowercase geometric type. Route: `web.snapshot` > `measure.text_match`.
- **Shape assembly loop.** Shapes fly apart along x and y and reassemble on a loop; every part returns to its start by the last frame. Also called geometric assembly animation, bauhaus animation. Route: `web.capture` > `measure.visual`.

## What makes it read

1. Only circles, squares, rectangles, triangles and straight bars; no curves other than whole circles or half circles.
2. Red #D7261E, yellow #F2C230 and blue #1D4E9E each cover at least 5% of the frame; black bars and type; off-white ground.
3. The largest shape covers at least 20% of the frame; composition is asymmetric.
4. Type is a geometric sans in one weight band (500 to 800), often lower-case only, set horizontally or at exactly 90 degrees.
5. Rotations in 90 degree steps; slides along x or y; 500 to 700 ms ease-in-out.
6. No gradients, no shadows, no outlines on colour fields; texture at most a 2% paper grain.

## Define the look first

- Typeface: geometric sans (Jost or Josefin Sans from the library, both OFL), weight 500 to 800, lower-case for the universal-alphabet sub-look. League Spartan is in the image itself (`font-family: 'League Spartan'`, variable weight 100 to 900, OFL; Blender takes its file from `fc-list : family file | grep 'League Spartan'`), set in one weight band 500 to 800; read the set headline back with `measure.layout`.
- Palette: off-white #F1EDE4, black #111111, red #D7261E, yellow #F2C230, blue #1D4E9E; each primary at least 5% of area.
- Layout: asymmetric; one dominant shape at 20 to 45% of the frame; thick black bars 2 to 4% of frame width; type at 0 or 90 degrees.
- Motion: assemble and disassemble: slides on x or y, rotations in 90 degree steps, 500 to 700 ms ease-in-out cubic, one shape at a time.
- Camera: none; flat orthographic.
- Texture: none, or paper grain at most 2 on `measure.grade`.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Black type on off-white at least 12:1; type on yellow only in black.
- **Palette and saturation:** Five colours exactly; saturation mean 35 or more on `measure.grade` (primaries carry the frame).
- **Texture and order:** Flat fills; an optional 1 to 2% paper grain for print sub-looks.
- **Measure:** `measure.grade`: palette colours 8 or fewer, saturation mean 35 or more, three hue groups (red, yellow, blue) each 5% or more of the top colours, grain 2 or less, palette distance to the swatch under 6.
- **Apply with:** `svg.render`, `web.capture`, `image.palette_lock`.

### Sound

- **Palette:** Mechanical and percussive: wood blocks, metal clanks, piano clusters, a click per shape landing; music with a steady machine pulse.
- **Tempo and rhythm:** 90 to 110 bpm; each assembled shape lands on a beat, quarter turns on half beats.
- **Mix and effects:** Hits short, low end at 80 to 120 Hz for heavy shapes; music ducked 8 dB under any voice. -14 LUFS.
- **Made with:** `sound.design`, `music.beats`, `mix.build`.

### Operations and skills used today

`svg.render`, `web.snapshot`, `web.capture`, `lottie.render`, `image.palette_lock`, `measure.grade`, `measure.layout`, `sandbox.run` (Pillow); library fonts (`library_search` kind font); skills `render-box-pages`.

### Worked source

A first-test source for this style is in `examples/common/grid/bauhaus-geometric/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Bauhaus geometric",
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

- `src/draw.py`: the program in `examples/common/grid/bauhaus-geometric/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

24 or 30 fps, on ones. Each shape enters by a straight slide or a 90 degree turn over 12 to 20 frames with an ease-in-out, lands with no overshoot, and holds. One shape moves at a time. Loops: the composition disassembles into its parts and reassembles over 4 to 8 seconds.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Fix a canvas and cell size, then step through the grid in equal cells. | `svg.render`, `music.beats`, `image.palette_lock`, `measure.layout` | `image.palette_lock`: `image.palette_lock` reports only the declared colours |
| `images` | In a page: Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values ... | `sandbox.run` | `measure.visual`: each asset against its approved sheet within tolerance |
| `proof` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Contrast: Black type on off-white at least 12:1; type on yellow only in black. | `measure.visual`, `measure.grade`, `svg.render`, `web.capture` | `measure.visual`: the same seed renders identical frames (`measure.visual` difference zero) |

No stage of this pipeline takes: Tempo and rhythm: 90 to 110 bpm; each assembled shape lands on a beat, quarter turns on ... (`theme-tempo` in the studio pipeline); Palette: Mechanical and percussive: wood blocks, metal clanks, piano clusters, a click ... (`score-sfx` in the studio pipeline); Mix and effects: Hits short, low end at 80 to 120 Hz for heavy shapes; music ducked 8 dB ... (`mix` in the studio pipeline).

## Loop

**Look brief.** Bauhaus geometric adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes bauhaus geometric look right"}`; `docs_list {q: "what goes wrong with bauhaus geometric"}`; `docs_list {q: "how do I check bauhaus geometric is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "bauhaus-geometric"` on each still; it checks red, yellow and blue, each a twentieth of the frame or more (`hues.count` 3 to 12); an off-white ground (`clipped.white` at most 0.05); no texture, or paper grain at most 2 (`texture.grain` at most 2). A take that fails it does not read as this style, however its colours look.
- `image.palette_lock` with the five colours: no stray colour after anti-alias snapping.
- `measure.grade`: saturation mean 35 or more; red, yellow and blue each at least 5% of the frame.
- Shapes from the SVG: only `circle`, `rect`, `polygon` with 3 or 4 points and `line`; rotations multiples of 90.
- `measure.layout`: type inside margins and not overlapping a shape edge by less than 2% of width.

Common failures:
- Pastel or muddy primaries from a colour picker: lock the five hex values.
- A drawn figure or a curve that is not a circle: rebuild from primitives.
- Everything centred: move the dominant shape off-centre by at least 15% of width.
- Saturation under 35 or a primary under 5%: enlarge the primary shapes or lay a primary field behind the subject; a field never covers the subject or its motion.
- A subject over a field of its own colour vanishes and its motion reads as none: outline it in black or keep its colour off that field.

## Not available yet

- A shape-vocabulary checker as an operation (today: parse the SVG in `sandbox.run`).

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Bauhaus
- https://en.wikipedia.org/wiki/De_Stijl
- https://fonts.google.com/specimen/Jost (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Bauhaus geometric", "bauhaus", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Signature: run `measure.grade` with `style: "bauhaus-geometric"` on each still; it checks red, yellow and blue, each a twentieth of the frame or more (`hues.count` 3 to 12); an off-white ground (`clipped.white` at most 0.05); no texture, or paper grain at most 2 (`texture.grain` at most 2) · search: "bauhaus style", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Bauhaus poster", "Neoplastic grid"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/grid.py`, `src/layers/shapes.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build grid** on its own branch (`src/layers/grid.py`: the grid and primary blocks; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `image.palette_lock` with the five colours: no stray colour after anti-alias snapping · search: "bauhaus geometric grid"
6. **Build shapes** on its own branch (`src/layers/shapes.py`: circles, squares and triangles; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `image.palette_lock` with the five colours: no stray colour after anti-alias snapping · search: "bauhaus geometric shapes"
7. **Build type** on its own branch (`src/layers/type.py`: the lower-case type; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `image.palette_lock` with the five colours: no stray colour after anti-alias snapping · search: "bauhaus geometric type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lock`, `measure.layout`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Bauhaus geometric grade", "Bauhaus geometric sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`grid` builds `src/layers/grid.py`; `shapes` builds `src/layers/shapes.py`; `type` builds `src/layers/type.py` · merge order: grid, then shapes, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the three primaries are trunk's `src/look.json`; a shape that crosses the grid is the grid owner's decision (`escalate`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Bauhaus poster sub-look's values into `src/look.json`, take-b the Neoplastic grid values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## Exact tilings (Tactile-JS)

For a periodic tiling, load `vendor/tactile.js` in a `type=module` script of a `web.capture` page: `new IsohedralTiling(tilingTypes[k])`, shape it with `setParameters` and its edge shapes, and fill the frame with `fillRegionBounds`. Every tile is exact, so there is no gap or overlap (checked: one tile's area times its aspects equals the period cell for all 81 types, within 4e-12). Animate the parameters from the seek time for a morphing pattern. Source: https://github.com/isohedral/tactile-js (BSD-3-Clause).
