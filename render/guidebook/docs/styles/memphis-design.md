---
name: memphis-design
title: Memphis design
description: Loud pastel and primary shapes with black outlines, squiggles, confetti, dot grids and zig-zags on white: the 1980s Memphis design look reused for youth brands, social templates and kids' TV.
aliases: memphis, memphis design, memphis style, memphis pattern, 80s memphis, squiggle pattern, confetti shapes, terrazzo pattern, postmodern design, 90s kids tv graphics, playful geometric pattern, 孟菲斯风格, 孟菲斯设计, 波普几何, zigzags, confetti, 80s design, squiggly, pastel shapes
not: Clean shapes without outline or pattern belong to Flat vector; neon on dark with grids and sunsets belongs to Retro 80s and 90s broadcast.
---

# Memphis design

Shapes clash on purpose: pink, mint, yellow and cobalt with black outlines, filled with dots and stripes, scattered with squiggles and confetti. Everything is slightly tilted and bounces.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Memphis pattern background.** A seamless tile of squiggles, dots and triangles on white with no focal object; for backgrounds and stories. Also called memphis seamless pattern, squiggle background. Route: `svg.render` > `image.sheet`.
- **Kids TV bumper.** Shapes bounce in on twos at 12 fps, logo wobbles, slide-whistle sound; five seconds. Also called 90s kids tv bumper, cartoon channel ident. Route: `web.capture` > `mix.build`.
- **Terrazzo backdrop.** Pastel ground with irregular chips in three palette colours; behind a product or card. Also called terrazzo product background, speckled stone backdrop. Route: `svg.render` > `measure.grade`.
- **Squiggle social template.** A tilted card with an offset black shadow, chunky headline, squiggles at the corners; text from a record. Also called memphis instagram template, playful social card. Route: `web.snapshot` > `measure.layout`.
- **Memphis object still.** Simple objects built from cylinders, cones and slabs in palette colours with pattern fills, flat-lit. Also called memphis furniture, postmodern object still life. Route: `svg.render` > `web.pdf`.

## What makes it read

1. Light ground (white or pale pastel), luma mean over 60.
2. At least four of pink, mint, yellow, cobalt each cover 4% or more of the frame; black for outlines and patterns.
3. Black outlines 3 to 4 px at 1080 on solid shapes; pattern fills (dots on a 12 to 20 px grid, stripes, zig-zags) on at least two shapes.
4. Confetti: 10 to 40 small triangles, squiggles and circles scattered at random rotations.
5. Type: chunky geometric or rounded display, rotated 3 to 10 degrees, often with an offset black shadow block.
6. Motion bounces: back-out overshoot of 10 to 20%, idle wiggle of 3 to 5 degrees.

## Define the look first

- Typeface: chunky rounded or geometric display (Rubik or Fredoka from the library, both OFL), weight 700 to 900.
- Palette: white #FFFFFF ground, black #111111, pink #FF6FB5, mint #3DDBB0, yellow #FFD23F, cobalt #2B50E8.
- Layout: scattered and tilted; 10 to 40 confetti marks; a hard offset shadow block (8 to 12 px, no blur) behind the main card.
- Motion: pop in with back-out overshoot over 200 to 300 ms, staggered 50 ms; idle wiggle 3 to 5 degrees at 1 to 2 Hz; squiggles draw on.
- Camera: none; flat.
- Texture: pattern fills (dots, stripes, zig-zags, terrazzo spots); no grain.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Black type on any palette colour at least 4.5:1; white type only on cobalt.
- **Palette and saturation:** Six colours; saturation mean 30 or more; at least four hues present.
- **Texture and order:** Pattern edges high: `measure.grade` texture edges well above Flat vector's.
- **Measure:** `measure.grade`: palette colours 6 to 12, saturation mean 30 or more, luma mean over 60, texture edges 8 or more (on the surround of a flat content panel), grain under 1, palette distance to the swatch under 6.
- **Apply with:** `svg.render`, `web.capture`, `lottie.render`.

### Sound

- **Palette:** Bright and cartoon: boings, pops, slide whistles, synth stabs; upbeat synth-pop or new-jack swing.
- **Tempo and rhythm:** 110 to 128 bpm; pops on eighth notes, wiggles in time with the beat.
- **Mix and effects:** Pops 10 dB under music, short; a bright high shelf. -14 LUFS.
- **Made with:** `sound.design`, `music.beats`, `mix.build`.

### Operations and skills used today

`svg.render`, `web.snapshot`, `web.capture`, `lottie.render`, `measure.grade`, `measure.layout`, `measure.text_match`, `measure.visual`, `sandbox.run` (Pillow); library fonts (`library_search` kind font); skills `render-box-pages`.

### Worked source

A first-test source for this style is in `examples/common/grid/memphis-design/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Memphis design",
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

- `src/draw.py`: the program in `examples/common/grid/memphis-design/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

30 fps, on ones (or 12 fps on twos for a hand-made bumper). Entrances pop with a 10 to 20% overshoot settled in 4 to 6 frames; confetti drifts and turns at constant rates whose periods divide the loop; squiggles wiggle 3 to 5 degrees.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Mix neon, primary and pastel colours with geometric shapes and bold repeats. | `image.palette_lock`, `measure.layout`, `sandbox.run` | `image.palette_lock`: `image.palette_lock` reports the image within the declared five to seven colours |
| `animation` | Camera: none; flat. | `svg.render`, `web.capture`, `measure.visual`, `sandbox.run` | `measure.visual`: Loop: `measure.visual` last frame against first is near zero. |
| `sound` | Tempo and rhythm: 110 to 128 bpm; pops on eighth notes, wiggles in time with the beat. | `sound.design`, `music.beats`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | Contrast: Black type on any palette colour at least 4.5:1; white type only on cobalt. | `measure.visual`, `media.verify`, `measure.grade`, `svg.render` | `measure.visual`: `measure.visual` against the style frame within tolerance |

## Loop

**Look brief.** Memphis design adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes memphis design look right"}`; `docs_list {q: "what goes wrong with memphis design"}`; `docs_list {q: "how do I check memphis design is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `measure.grade`: saturation mean 30 or more, luma mean over 60, at least four hues each 4% of the frame, texture edges 8 or more (beside a flat content panel such as a screen, a chart or a card, read edges on the surround: crop the panel out before `measure.grade`).
- Signature: run `measure.grade` with `style: "memphis-design"` on each still; it checks a white ground (`clipped.white` 0.5 to 1); no grain (`texture.grain` at most 0.15); flat pattern fills (`tone.levels` at most 16); black outlines (`lines.luma` at most 30). A take that fails it does not read as this style, however its colours look.
- `measure.layout`: main text inside the safe area and not covered by confetti.
- tesseract in `sandbox.run` reads the headline through the pattern (`measure.text_match` scores a picture against a described subject and reads no letters).
- Loop: `measure.visual` last frame against first is near zero.

Common failures:
- Confetti over the words: keep a clear zone around text.
- Text contrast fails over the margin colour: when the panel is kept clear and the colour goes in the margins above and below it, a title or caption that also sits in a margin lands on that colour. Set every word in a margin on a plate in the ground colour (white, black ink) from the first take, so the margin colour can grow for saturation and hues without ever sitting under a letter.
- No outlines: add 3 to 4 px black strokes to solid shapes.
- Muted colours: lock the six hex values.
- Edges under 8 beside a flat screen or chart: read them on the surround with the panel cropped out, and add confetti in the surround only; the panel stays flat to stay legible.
- Saturation or hues short: add colour behind the subject (pattern ground, shapes in the margins), never over it.

## Not available yet

- A pattern-density reading per region as one op (today: crop the surround in the take, then `measure.grade`).

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Memphis_Group
- https://fonts.google.com/specimen/Rubik (SIL Open Font License)
- https://fonts.google.com/specimen/Fredoka (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Memphis design", "memphis", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: `measure.grade`: saturation mean 30 or more, luma mean over 60, at least four hues each 4% of the frame, texture edges 8 or more (beside a flat content panel such as a screen, a chart or a card, read edges on the surround: crop the panel out before `measure.grade`) · search: "memphis design", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Memphis pattern background", "Squiggle social template"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/pattern.py`, `src/layers/shapes.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build pattern** on its own branch (`src/layers/pattern.py`: squiggles, dots and terrazzo; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "memphis-design"` on each still; it checks a white ground (`clipped.white` 0.5 to 1); no grain (`texture.grain` at most 0.15); flat pattern fills (`tone.levels` at most 16); black outlines (`lines.luma` at most 30) · search: "memphis design pattern"
6. **Build shapes** on its own branch (`src/layers/shapes.py`: the large shapes; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "memphis-design"` on each still; it checks a white ground (`clipped.white` 0.5 to 1); no grain (`texture.grain` at most 0.15); flat pattern fills (`tone.levels` at most 16); black outlines (`lines.luma` at most 30) · search: "memphis design shapes"
7. **Build type** on its own branch (`src/layers/type.py`: the type; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "memphis-design"` on each still; it checks a white ground (`clipped.white` 0.5 to 1); no grain (`texture.grain` at most 0.15); flat pattern fills (`tone.levels` at most 16); black outlines (`lines.luma` at most 30) · search: "memphis design type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout`, `measure.grade`, `measure.text_match` · world `world_change` · check: every item under Checks, legible text included · search: "Memphis design grade", "Memphis design sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`pattern` builds `src/layers/pattern.py`; `shapes` builds `src/layers/shapes.py`; `type` builds `src/layers/type.py` · merge order: pattern, then shapes, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette is trunk's `src/look.json`; a clash in `src/draw.py` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Memphis pattern background sub-look's values into `src/look.json`, take-b the Squiggle social template values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
