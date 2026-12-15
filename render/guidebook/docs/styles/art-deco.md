---
name: art-deco
title: Art deco
description: Symmetric compositions of gold lines, sunbursts, fans, chevrons and stepped forms on black or deep teal, with tall condensed capitals: the 1920s and 1930s luxury look for titles, posters and premium brands.
aliases: art deco, deco, gatsby style, roaring twenties, 1920s poster, 1930s poster, jazz age design, gold and black luxury, streamline moderne, deco ornament, sunburst ornament, 装饰艺术, 装饰艺术风格, 盖茨比风格, 1920s, twenties glamour, great gatsby, gold and black
not: Black, white and one accent with hard shadows and grain belong to Limited palette and noir; glossy materials belong to Glass and liquid gloss.
---

# Art deco

A mirror-symmetric frame of thin gold lines, sunbursts and stepped forms on a dark ground, with tall capitals spaced wide. It reads as luxury through symmetry, repetition and metal, not through detail.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Gold on black title.** A centred title in spaced capitals inside a stepped gold frame and a fan of 16 rays on black. Also called gatsby gold title, luxury gold title card. Route: `svg.render` > `web.capture`.
- **Streamline moderne.** Rounded ends and three horizontal speed lines, cream and teal ground instead of black, motion runs left to right. Also called streamline design, speed lines deco, 1930s streamline. Route: `web.capture` > `measure.grade`.
- **Liner travel poster.** A ship or train seen head-on and symmetric, sky in two flat bands, title in spaced capitals at the base. Also called deco travel poster, ocean liner poster. Route: `svg.render` > `web.pdf`.
- **Skyscraper key art.** Stepped towers rising on the axis with searchlight rays behind; gold edges, teal ground. Also called deco skyscraper, ziggurat skyline. Route: `svg.render` > `measure.grade`.
- **Deco fan pattern.** Repeated fans or scallops in a half-drop tile, gold lines on teal; seamless tile for backgrounds. Also called art deco pattern, fan tile pattern, scallop pattern. Route: `svg.render` > `image.sheet`.

## What makes it read

1. Left-right mirror symmetry: the frame and its mirror differ in under 8% of pixels (outside the words).
2. Dark ground (luma mean under 30 on `measure.grade`); gold covers 15 to 35% of the frame; cream only for type and fine lines.
3. Ornament from parallel line bundles of 3 to 5 lines, sunburst rays in multiples of 8, chevrons and stepped (ziggurat) outlines.
4. Type: tall condensed or geometric capitals, letter-spacing 0.1 to 0.2em, centred on the axis.
5. Gold shaded in two or three flat steps (dark, mid, highlight), never a photographic metal.
6. Motion opens from the centre outwards: rays fan, frames step out, slow and even.

## Define the look first

- Typeface: condensed or geometric display capitals (Poiret One, Limelight or Josefin Sans from the library, all OFL), tracking 0.1 to 0.2em. League Spartan is in the image itself (`font-family: 'League Spartan'`, variable weight 100 to 900, OFL; Blender takes its file from `fc-list : family file | grep 'League Spartan'`): use it when the library is not at hand, and read the set headline back with `measure.layout`.
- Palette: black #0D0D0D or deep teal #0F3B3A ground, gold #C9A227 with shade #8A6D1A, cream #EFE6CF, one jewel accent emerald #1F6F50.
- Layout: vertical mirror axis at the frame centre; a framing border of 3 to 5 parallel lines; a sunburst or fan behind the title; stepped corners.
- Motion: symmetric reveals from the centre, rays fan out over 800 to 1200 ms ease-in-out, a light sweep across the gold once per shot.
- Camera: none, or a slow push-in of 3 to 5% over the shot.
- Texture: none; gold in two or three flat steps; no grain.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Cream or gold type on black at least 7:1.
- **Palette and saturation:** Dark ground dominant, gold 15 to 35%, cream under 10%; saturation mean 15 to 35.
- **Texture and order:** Flat steps; an optional single light sweep (a 10% wide band) across gold during motion.
- **Measure:** `measure.grade`: luma mean under 30, palette colours 8 or fewer, grain under 1, palette distance to the swatch under 6; mirror difference under 8% (computed in `sandbox.run`).
- **Apply with:** `svg.render`, `web.capture`, `ffmpeg.run`.

### Sound

- **Palette:** Jazz-age: muted brass, upright bass, brushed snare, piano stabs, a shimmer or chime on each gold reveal.
- **Tempo and rhythm:** Swing at 110 to 140 bpm, or a slow orchestral swell for luxury titles.
- **Mix and effects:** Warm, slight room reverb (0.8 to 1.2 s); chimes 10 dB under music. -14 LUFS.
- **Made with:** `sound.design` (chimes, shimmer), `music.beats`, `mix.build`.

### Operations and skills used today

`svg.render`, `web.snapshot`, `web.capture`, `measure.grade`, `measure.layout`, `measure.text_match`, `sandbox.run` (Pillow, numpy); library fonts (`library_search` kind font); skills `render-box-pages`, `render-box-read-text`.

### Worked source

A first-test source for this style is in `examples/common/grid/art-deco/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Art deco",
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

- `src/draw.py`: the program in `examples/common/grid/art-deco/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

24 fps, on ones. Reveals mirror about the centre: rays fan over 20 to 30 frames, framing lines draw outwards from the axis, type fades or rises 2% with an ease-in-out. One light sweep per shot over 12 to 18 frames. Hold the finished title at least 2 seconds.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Build on symmetry and geometric forms, which set Deco apart from Art Nouveau. | `svg.render`, `image.palette_lock`, `measure.layout`, `web.capture` | `image.palette_lock`: `image.palette_lock` reports no out-of-palette pixel |
| `images` | Take the fragmented, cubist-influenced geometry as the motif language. | `sandbox.run` | `measure.visual`: each asset against its approved sheet within tolerance |
| `proof` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Contrast: Cream or gold type on black at least 7:1. | `measure.visual`, `measure.grade`, `sandbox.run`, `svg.render` | `measure.visual`: `measure.visual` between the frame and its mirror shows the symmetric parts match |

No stage of this pipeline takes: Tempo and rhythm: Swing at 110 to 140 bpm, or a slow orchestral swell for luxury titles. (`theme-tempo` in the studio pipeline); Palette: Jazz-age: muted brass, upright bass, brushed snare, piano stabs, a shimmer or ... (`score-sfx` in the studio pipeline); Mix and effects: Warm, slight room reverb (0.8 to 1.2 s); chimes 10 dB under music. (`mix` in the studio pipeline).

## Loop

**Look brief.** Art deco adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes art deco look right"}`; `docs_list {q: "what goes wrong with art deco"}`; `docs_list {q: "how do I check art deco is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: gold on a solid dark ground, letters spaced 0.1 em or more, rays kept a letter height clear.
- Mirror difference under 8% of pixels outside the words (`sandbox.run`: compare the frame with its flip).
- `measure.grade`: luma mean under 30, gold share 15 to 35%.
- `measure.layout`: title centred on the axis within 1% of width, spacing of capitals 0.1em or more.
- tesseract in `sandbox.run` reads the title (`measure.text_match` scores a picture against a described subject and reads no letters).

Common failures:
- Photographic gold texture: replace with two or three flat steps.
- Asymmetric ornament: draw one half and mirror it.
- Too much cream: keep cream to type and fine lines under 10%.

## Not available yet

- A symmetry reading in `measure.grade` (today: numpy in `sandbox.run`).

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Art_Deco
- https://en.wikipedia.org/wiki/Streamline_Moderne
- https://fonts.google.com/specimen/Poiret+One (SIL Open Font License)
- https://fonts.google.com/specimen/Limelight (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Art deco", "art deco", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Mirror difference under 8% of pixels outside the words (`sandbox.run`: compare the frame with its flip) · search: "deco", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Gold on black title", "Liner travel poster"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/ground.py`, `src/layers/figure.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build ground** on its own branch (`src/layers/ground.py`: the sunburst or fan ground; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade`: luma mean under 30, gold share 15 to 35% · search: "art deco ground"
6. **Build figure** on its own branch (`src/layers/figure.py`: the stepped figure or building; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade`: luma mean under 30, gold share 15 to 35% · search: "art deco figure"
7. **Build type** on its own branch (`src/layers/type.py`: the title in its frame; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade`: luma mean under 30, gold share 15 to 35% · search: "art deco type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout`, `measure.grade`, `measure.text_match` · world `world_change` · check: every item under Checks, legible text included · search: "Art deco grade", "Art deco sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`ground` builds `src/layers/ground.py`; `figure` builds `src/layers/figure.py`; `type` builds `src/layers/type.py` · merge order: ground, then figure, then type (type is set last, on top); one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the gold and palette values are trunk's `src/look.json`; a layer order clash in `src/draw.py` is `take_both` with type last. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Gold on black title sub-look's values into `src/look.json`, take-b the Liner travel poster values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## Exact tilings (Tactile-JS)

For a periodic tiling, load `vendor/tactile.js` in a `type=module` script of a `web.capture` page: `new IsohedralTiling(tilingTypes[k])`, shape it with `setParameters` and its edge shapes, and fill the frame with `fillRegionBounds`. Every tile is exact, so there is no gap or overlap (checked: one tile's area times its aspects equals the period cell for all 81 types, within 4e-12). Animate the parameters from the seek time for a morphing pattern. Source: https://github.com/isohedral/tactile-js (BSD-3-Clause).
