---
name: swiss-international-grid
title: Swiss grid typography
description: Type and flat fields placed on a strict column and baseline grid, flush left, in black, white and one signal red: the International Typographic Style used for posters, identities and information.
aliases: swiss style, swiss design, international typographic style, international style typography, grid typography, swiss poster, swiss grid, helvetica look, modernist typography, neue grafik look, flush left ragged right, objective typography, 瑞士风格, 国际主义平面风格, 网格排版, strict grid, column grid, sans-serif type, sans serif, neutral typography, clean grid typography
not: Words as the moving subject belong to Kinetic typography; illustrated shapes and figures belong to Flat vector.
---

# Swiss grid typography

Every text block and field starts on a column line and every baseline sits on one rhythm. Colour is black and white with one red; hierarchy comes from size and position, never from ornament.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Swiss poster.** One giant word or numeral bleeding off an edge, small body text in two columns, red field behind a third of the frame. Also called swiss poster design, typographic grid poster. Route: `svg.render` > `web.pdf`.
- **Concrete numerals.** Numerals 40 to 60% of frame height set in bold, stacked on the grid; counts and dates as the picture. Also called big number poster, numeral grid. Route: `web.snapshot` > `measure.layout`.
- **Identity manual page.** Logo, clear space and colour chips laid on a visible 12-column grid with captions in 9 pt. Also called brand guidelines page, corporate identity manual. Route: `typst.compile` > `web.pdf`.
- **Wayfinding signage.** White type on black or black on yellow panels, square pictograms on the cap height, arrows at 90 degree steps. Also called transit signage style, signage typography, wayfinding style. Route: `svg.render` > `measure.layout`.
- **Grid build motion.** Columns draw in as thin rules, then blocks slide along them; the grid lines fade at the hold. Also called grid animation, swiss motion design. Route: `web.capture` > `measure.visual`.

## What makes it read

1. Every text block's left edge sits on one of at most four column lines (12-column grid, gutter 2% of width).
2. Baselines fall on an 8 px rhythm at 1080 (measure: baseline y modulo 8 is 0 for every line).
3. One grotesque family, two weights (regular and bold), two or three sizes with a ratio of 3:1 or more between the largest and the body.
4. Flush left, ragged right; no centred or justified text, no text on a curve, no drop shadows.
5. Palette black, white, one signal red; red covers 5 to 15% of the frame; grey only as a 15% tint field.
6. At least 30% of the frame is empty ground; the largest element touches or crosses an edge (asymmetric balance).
7. Photographs, when used, are cut to grid fields in black and white.

## Define the look first

- Typeface: one neo-grotesque (Inter or Archivo from the library, both OFL), weights 400 and 700, tracking -0.02em on display sizes, 0 on body. League Spartan is in the image itself (`font-family: 'League Spartan'`, variable weight 100 to 900, OFL; Blender takes its file from `fc-list : family file | grep 'League Spartan'`): use it when the library is not at hand, and read the set headline back with `measure.layout`.
- Palette: white ground #FFFFFF, black #111111, signal red #E30613 (5 to 15% of area), optional 15% grey field #D9D9D9.
- Layout: 12 columns, gutter 2% of width, margins 6%, 8 px baseline grid at 1080; flush left; one very large element (numeral or word at 30 to 60% of frame height).
- Motion: moves on grid axes only (x or y, never diagonal), 300 to 400 ms ease-out cubic, 80 ms stagger, then hold at least 1.5 s.
- Camera: none; orthographic, frame-aligned.
- Texture: none: grain under 1 on `measure.grade`, edges crisp.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Text on ground at least 12:1 (black on white); red on white only for words 4% of frame height or larger.
- **Palette and saturation:** Three colours plus an optional grey tint; saturation mean under 15 on `measure.grade` because the ground dominates.
- **Texture and order:** None. Never blur, grain or glow.
- **Measure:** `measure.grade`: palette colours 6 or fewer, saturation mean under 15, luma mean over 70, grain under 1, palette distance to the page's swatch under 6.
- **Apply with:** `web.capture`, `web.snapshot`, `typst.compile`, `web.pdf`.

### Sound

- **Palette:** Dry and precise: clicks, ticks, typewriter or relay sounds on each block's arrival; minimal electronic or piano music.
- **Tempo and rhythm:** 100 to 120 bpm, moves land on the beat; long holds carry silence or a sustained pad.
- **Mix and effects:** Ticks short (under 50 ms), 14 dB under music; no reverb tails over 0.4 s. -14 LUFS.
- **Made with:** `sound.design` (ticks, clicks), `music.beats`, `mix.build`.

### Operations and skills used today

`web.snapshot`, `web.capture`, `typst.compile`, `web.pdf`, `svg.render`, `measure.layout`, `measure.text_match`, `measure.grade`, `sandbox.run` (Pillow); library fonts (`library_search` kind font); skills `render-box-pages`, `render-box-read-text`.

### Worked source

A first-test source for this style is in `examples/common/grid/swiss-international-grid/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Swiss grid typography",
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

- `src/draw.py`: the program in `examples/common/grid/swiss-international-grid/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

30 fps, on ones. Blocks slide in along one grid axis over 9 to 12 frames with an ease-out, staggered by 2 to 3 frames, then hold at least 45 frames. A cut replaces the whole layout at once; no cross-dissolves. Loops: one field wipes across a column and back.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Start every design from a mathematical grid, margins and columns first. | `typst.compile`, `measure.layout`, `measure.grade` | `measure.layout`: `measure.layout` finds every block's left edge on a column line within 1 px |
| `images` | Leave fields empty on purpose and render with `web.pdf` or `typst.compile`. | `web.pdf`, `typst.compile`, `sandbox.run` | `measure.visual`: the made frame against its approved anchor or proof frame within tolerance |
| `proof` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Contrast: Text on ground at least 12:1 (black on white); red on white only for words 4% of frame height or larger. | `measure.grade`, `web.capture`, `web.snapshot`, `typst.compile` | `measure.grade`: `measure.grade`: saturation mean under 15, red share 5 to 15% of the frame, grain under 1. |

No stage of this pipeline takes: Tempo and rhythm: 100 to 120 bpm, moves land on the beat; long holds carry silence or a ... (`theme-tempo` in the studio pipeline); Palette: Dry and precise: clicks, ticks, typewriter or relay sounds on each block's ... (`score-sfx` in the studio pipeline); Mix and effects: Ticks short (under 50 ms), 14 dB under music; no reverb tails over 0.4 ... (`mix` in the studio pipeline).

## Loop

**Look brief.** Swiss grid typography adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes swiss grid typography look right"}`; `docs_list {q: "what goes wrong with swiss grid typography"}`; `docs_list {q: "how do I check swiss grid typography is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `measure.layout` on the SVG of every rest frame: no overlap, margins at least 6%, text left edges on at most four x positions.
- Baselines: every text element's y modulo 8 is 0 at 1080 (read from the SVG).
- `measure.grade`: saturation mean under 15, red share 5 to 15% of the frame, grain under 1.
- tesseract in `sandbox.run` reads every word (`measure.text_match` scores a picture against a described subject and reads no letters).

Common failures:
- Centred text from a template: set `text-anchor: start` and a column x.
- Too many sizes: collapse to two or three on a 3:1 ratio.
- Red used as a second ground: keep red under 15% of area.

## Not available yet

- A baseline-grid checker as an operation (today: read the SVG in `sandbox.run`).
- Raster typeface reading: no operation names the face in a picture; the SVG carries the family.

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/International_Typographic_Style
- https://fonts.google.com/specimen/Inter (SIL Open Font License)
- https://fonts.google.com/specimen/Archivo (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Swiss grid typography", "swiss style", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: `measure.layout` on the SVG of every rest frame: no overlap, margins at least 6%, text left edges on at most four x positions · search: "swiss design", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Swiss poster", "Identity manual page"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/grid.py`, `src/layers/image.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build grid** on its own branch (`src/layers/grid.py`: the column grid and margins; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Baselines: every text element's y modulo 8 is 0 at 1080 (read from the SVG) · search: "swiss grid typography grid"
6. **Build image** on its own branch (`src/layers/image.py`: image and shape blocks; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Baselines: every text element's y modulo 8 is 0 at 1080 (read from the SVG) · search: "swiss grid typography image"
7. **Build type** on its own branch (`src/layers/type.py`: the type on the grid; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Baselines: every text element's y modulo 8 is 0 at 1080 (read from the SVG) · search: "swiss grid typography type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout`, `measure.text_match`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Swiss grid typography grade", "Swiss grid typography sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`grid` builds `src/layers/grid.py`; `image` builds `src/layers/image.py`; `type` builds `src/layers/type.py` · merge order: grid, then image, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: columns, gutter and baseline are trunk's `src/look.json`; anything off the grid is the grid owner's decision (`escalate`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Swiss poster sub-look's values into `src/look.json`, take-b the Identity manual page values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## Exact grid sheets as SVG (satori)

For a style-guide sheet, card grid or UI board as vector, run a `sandbox.run` node script that imports satori from `/opt/tools/weblibs/node_modules/satori/dist/index.js`, builds rows of flex boxes with `gap` (satori has flexbox, not CSS grid) and a font read from `/usr/share/fonts` (TTF or OTF), and writes the SVG. Boxes land on whole pixels; check positions in the SVG against the stated grid. Source: https://github.com/vercel/satori (MPL-2.0).
