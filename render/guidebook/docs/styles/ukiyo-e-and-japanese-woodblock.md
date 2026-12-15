---
name: ukiyo-e-and-japanese-woodblock
title: Ukiyo-e and Japanese woodblock
description: Multi-block colour prints in the Edo manner: an even black keyblock, flat water-based inks, one bokashi gradient, wood grain and flat perspective.
aliases: ukiyo-e, ukiyoe, japanese woodblock print, japanese print style, edo print, hokusai style, hiroshige style, bokashi, mokuhanga, 浮世绘, 浮世绘风格, 日本木版画, japanese prints, edo prints, wave print
not: Black relief cuts with gouge marks belong to Pen-and-ink and engraving (woodcut and linocut); soft washes and bleeding edges belong to Painted, watercolour and matte.
---

# Ukiyo-e and Japanese woodblock

Multi-block colour prints: a fine, even black outline from the keyblock, flat inks laid block by block, a single bokashi gradient in the sky or water, wood grain showing in flat areas, and flat, high-horizon composition with a title cartouche.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Landscape and famous places.** High horizon, travellers small in the foreground, a Prussian-blue bokashi at the top 20 to 30 % of the frame, a vertical cartouche top right. Also called meisho print, landscape print. Route: `sandbox.run` and on: sandbox.run (Pillow blocks) > ffmpeg.run.
- **Great wave and weather.** Claw-tipped waves in two blues and white, rain as straight parallel lines at 70 to 80 degrees, foam as white dots. Also called wave print, rain lines print. Route: `svg.render` and on: svg.render > web.capture.
- **Actor and beauty bust.** Half-length figure filling 70 % of the frame on a dark mica-like ground, patterned robe, face with a line nose and no shading. Also called okubi-e, kabuki print. Route: `web.snapshot` and on: web.snapshot > web.capture.
- **Shin-hanga twilight.** Twentieth-century revival: softer gradients in three places, lit windows and lamps, evening blues and oranges, grain still visible. Also called shin hanga, new prints. Route: `sandbox.run` and on: sandbox.run > image.palette_lut > ffmpeg.run.
- **Surimono greeting print.** Small square print with blind embossing (a 1 px light and dark relief) and metallic ink accents, a poem block in the corner. Also called surimono, embossed print. Route: `svg.render` and on: svg.render > image.edit.

## What makes it read

1. One black keyblock outline, even in width (2 to 3 px at 1080p), never tapered like a brush.
2. Five to seven flat inks; each fill is one ink.
3. One bokashi gradient a scene: a single ink fading to paper over 20 to 30 % of the frame.
4. Wood grain and paper fibre show in flat areas.
5. Flat perspective: high horizon, stacked planes, no cast shadows.
6. A title cartouche, a rectangle with vertical text, top right or top left.
7. Figures and waves are patterns: repeated motifs, clawed foam, parallel rain.
8. Colours are muted earth and indigo with one vermilion accent.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Landscape and famous places, Great wave and weather, Actor and beauty bust, Shin-hanga twilight, Surimono greeting print).

- Palette: washi #EFE4CC, sumi #1B1B1B, Prussian blue #1F3A68, indigo #22313F, vermilion #D9472B, ochre #C8963E, sage #9DB29A.
- Line: keyblock 2 to 3 px sumi, even width.
- Light: none; one bokashi gradient instead.
- Camera: flat, layered planes; parallax slides only.
- Motion: planes slide at 0.5 to 1 % of frame width a second; water and rain stepped on fours (6 fps).
- Texture: wood grain and fibre: grain (measure.grade texture) 2 to 5.
- Type: a vertical cartouche; Latin titles in a classic serif, small caps. Chinese or kanji captions in the image's QIJI face (a Ming woodblock cut, OFL-1.1), font-family 'QIJI', 'Noto Serif CJK SC', serif, at 24 px or more; check every character of the line is in the face before the final.

## Build it

### In a page

For brush-drawn key lines with tapering pressure drawn from stroke paths, `image.mypaint` paints with MyPaint's own brushes (`classic/ink_blot` or `deevad/brush`; an unknown name is refused with the list the image has): one stroke a path with pressure, the same strokes giving the same pixels, so a stroke-by-stroke reveal is the same file with more strokes each frame.

Build each block as its own SVG layer (key outline, then one layer an ink) in a HyperFrames page, multiplied over a washi texture made once in `sandbox.run` (Pillow noise stretched along one axis for grain). The bokashi is a two-stop linear gradient from one ink to transparent. For moving water, author four drawings and step them; for parallax, `matte.render` with flat cards. Snap every frame to the inks with `image.palette_lut` before encoding.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** keyblock near 10 % luma, paper 85 to 90 %; no pure white.
- **Palette and saturation:** the top ten colours hold 60 % or more (the grain spreads each block over nearby 5-bit colours, so the 5-bit count runs far above the number of blocks); saturation mean 15 to 35 (muted).
- **Texture and order:** grain 2 to 5; edges 5 to 9 % (keyblock lines; the stretched wood grain adds steps).
- **Apply with:** `image.palette_lut` (woodblock inks), `web.capture`, `matte.render`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Shakuhachi, koto and shamisen phrases with space between them, temple bell or wood block on scene changes, wind and water beds; 60 to 80 bpm or free time; -16 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`web.capture`, `svg.render`, `sandbox.run`, `matte.render`, `image.palette_lut`, `measure.grade`, `measure.layout`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Ukiyo-e and Japanese woodblock title card that settles in two seconds.",
  "style": "Ukiyo-e and Japanese woodblock",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` palette: the top ten colours hold 60 % or more, saturation mean 15 to 35"
  ],
  "op": "web.capture",
  "params": {
    "fps": 30
  },
  "sources": [
    "index.html",
    "src/look.md"
  ]
}
```

- `index.html`: an inline SVG at 512 by 512 in the look's palette with one title that settles by 2 s, driven only by the capture's seek time.
- `src/look.md`: the look brief.

**Judge first.** `media.verify` for size and count; `measure.grade` on a `web.snapshot` at 1.9 s with the ink swatch as reference.

## Motion

24 fps playback with drawn motion on fours (6 drawings a second) so it reads as printed plates; slides are linear and slow. Hold each composition 3 to 4 s; transitions are slow cross-dissolves through paper colour over 1 s.

## Production

This style follows the `hand-drawn-2d` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `animatic`, `cleanup`, `sound`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Make gradations by grading ink across a moistened area of one block, so it bleeds softly. | `web.capture`, `image.palette_lock` | `image.palette_lock`: `image.palette_lock` reports only the declared inks and paper |
| `storyboard` | Compose asymmetrically from an unusual, often high viewpoint, crop elements at the edges and keep areas flat. | `web.capture` | `measure.text_match`: each board or layout frame scores above its negatives against its written description |
| `layout-bg` | Camera: flat, layered planes; parallax slides only. | `measure.grade` | `measure.grade`: Against its nearest neighbour (painted-watercolour-and-matte): the same brief in both looks sits at least 8 % ... |
| `key-animation` | Animate waves, rain and mist in layers with `web.capture`, keeping the print surface fixed. | `web.capture`, `measure.grade` | `measure.grade`: `measure.grade` palette: the top ten colours hold 60 % or more, saturation mean 15 to 35. |
| `ink-paint` | Light: none; one bokashi gradient instead. | `web.capture`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `compositing` | First and last frames from the First render world on `web.capture`, judged before the whole piece is made. | `web.capture`, `image.mypaint` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Hold each composition 3 to 4 s; transitions are slow cross-dissolves through paper colour over 1 s. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `grade-deliver` | Contrast: keyblock near 10 % luma, paper 85 to 90 %; no pure white. | `measure.visual`, `image.palette_lut`, `web.capture`, `matte.render` | `measure.visual`: `measure.visual` against the style frame within tolerance |

## Loop

**Look brief.** Ukiyo-e and Japanese woodblock adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes ukiyo-e and japanese woodblock look right"}`; `docs_list {q: "what goes wrong with ukiyo-e and japanese woodblock"}`; `docs_list {q: "how do I check ukiyo-e and japanese woodblock is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` palette: the top ten colours hold 60 % or more, saturation mean 15 to 35; `measure.grade` texture: grain 2 to 5 and edges 5 to 9 %; one gradient region a frame: the luma of the bokashi band rises steadily across 20 to 30 % of the frame.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` palette: the top ten colours hold 60 % or more, saturation mean 15 to 35 · 2 texture on that still, check: `measure.grade` texture: grain 2 to 5 and edges 5 to 9 % · 3 motion at the look's own cadence, check: one gradient region a frame: the luma of the bokashi band rises steadily across 20 to 30 % of the frame · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: key-block ink on the paper or a pale band, never dark ink on indigo.
- `measure.grade` palette: the top ten colours hold 60 % or more, saturation mean 15 to 35.
- `measure.grade` texture: grain 2 to 5 and edges 5 to 9 %.
- one gradient region a frame: the luma of the bokashi band rises steadily across 20 to 30 % of the frame.
- Against its nearest neighbour (painted-watercolour-and-matte): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Painterly edges from a filter: draw blocks as hard vector fills, the grain only inside them.
- Too many gradients: one bokashi a scene, everything else flat.
- Black outlines that taper: set one stroke width and round joins.

## Not available yet

- A wood-grain generator with directional figure; today it is Pillow noise stretched along one axis.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: grain 2-5 4.65; edges 5-9 6.78; sat 15-35 27.3; against painted-watercolour-and-matte palette distance 8.86 %, edges +6.77, grain +2.45 | poster frame: grain 2-5 4.65; edges 5-9 7.36; sat 15-35 26.22; against painted-watercolour-and-matte palette distance 9.79 %, edges +7.36, grain +2.45.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Ukiyo-e
- https://en.wikipedia.org/wiki/Woodblock_printing_in_Japan
- https://en.wikipedia.org/wiki/Bokashi_(printing)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Ukiyo-e and Japanese woodblock", "ukiyo-e", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: `measure.grade` palette: the top ten colours hold 60 % or more, saturation mean 15 to 35 · search: "ukiyoe", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Landscape and famous places", "Great wave and weather"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/key.js`, `src/parts/colour.js`, `src/parts/cartouche.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build key** on its own branch (`src/parts/key.js`: the key block outlines; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` texture: grain 2 to 5 and edges 5 to 9 % · search: "ukiyo-e key"
6. **Build colour** on its own branch (`src/parts/colour.js`: the colour blocks; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` texture: grain 2 to 5 and edges 5 to 9 % · search: "ukiyo-e colour"
7. **Build cartouche** on its own branch (`src/parts/cartouche.js`: the title cartouche; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` texture: grain 2 to 5 and edges 5 to 9 % · search: "ukiyo-e cartouche"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lut`, `measure.layout`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Ukiyo-e and Japanese woodblock grade", "Ukiyo-e and Japanese woodblock sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`key` builds `src/parts/key.js`; `colour` builds `src/parts/colour.js`; `cartouche` builds `src/parts/cartouche.js` · merge order: key block, then colour, then cartouche, the order a print is pulled; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette and paper are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in block order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Landscape and famous places sub-look's values into `src/look.md`, take-b the Great wave and weather values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/mypaint/libmypaint (libmypaint, ISC) and https://github.com/mypaint/mypaint-brushes (CC0-1.0): the stroke brushes
