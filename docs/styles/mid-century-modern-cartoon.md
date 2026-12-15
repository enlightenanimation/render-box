---
name: mid-century-modern-cartoon
title: Mid-century modern cartoon
description: 1950s modern cartoons and print ads: angular characters, off-register flat colour with dry-brush texture, atomic shapes and limited animation held on twos and threes.
aliases: mid-century modern, mid century cartoon, 1950s cartoon, fifties style, upa style, atomic age, atomic style, retro 50s illustration, googie, 1950s advertising, 中世纪现代风格, 五十年代卡通, 复古五十年代, 50s cartoon, 1950s tv cartoon, fifties cartoon, angular characters, limited animation, retro tv cartoon
not: Clean modern flat shapes without texture or offset belong to Flat vector; rigged cut-out characters belong to 2D cut-out and rigged puppet.
---

# Mid-century modern cartoon

1950s modern cartoons and print advertising: angular characters, flat colour printed slightly off its line art, dry-brush texture, boomerangs and starbursts, and limited animation that holds poses and moves only what speaks.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Limited animation short.** Held poses with only mouth and one arm moving, on threes, abstract colour-field backgrounds. Also called upa cartoon. Route: `web.capture` and on: web.capture > ffmpeg.run.
- **Atomic-age advertising.** Boomerangs, starbursts and orbits, a smiling product, mustard and teal on cream, script headline. Also called atomic ad, googie ad. Route: `svg.render` and on: svg.render > web.capture.
- **Overprint picture book.** Three inks that multiply where they overlap, crayon-textured fills, line art in one dark ink. Also called picture book print, overprint. Route: `sandbox.run` and on: sandbox.run (Pillow multiply) > ffmpeg.run.
- **Jazz title sequence.** Bars and rectangles cut to a jazz score, hand-lettered names, two or three colours on black. Also called 50s title sequence, jazz titles. Route: `web.capture` and on: web.capture > score.from_cuts.
- **Textile pattern print.** Repeat tile of leaves, atoms or dishes in three inks, off-register 4 px, used as backgrounds and loops. Also called 50s pattern, scandinavian pattern. Route: `sandbox.run` and on: sandbox.run > web.capture.

## What makes it read

1. Characters are angular and geometric: triangles, trapezoids, tiny feet.
2. Colour fills are offset 3 to 8 px from their line art, as if printed off register.
3. Fills carry dry-brush or crayon texture; grain 2 to 6.
4. Line art is thin (1 to 2 px), charcoal, and sometimes stops short of closing.
5. Backgrounds are abstract colour fields, boomerangs, starbursts and simple furniture.
6. Palette is mustard, teal, burnt orange, olive and pink on cream.
7. Animation is limited: poses hold, only what speaks or acts moves.
8. Type is hand-cut and bouncy, mixed sizes on a slant.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Limited animation short, Atomic-age advertising, Overprint picture book, Jazz title sequence, Textile pattern print).

- Palette: cream #F2E6CF, charcoal #2D2A26, mustard #E1A730, teal #2A7F84, burnt orange #D35F2B, olive #8A8F3C, pink #E8A3A0.
- Line: charcoal 1 to 2 px, open in places.
- Light: none; one flat shadow shape where needed.
- Camera: flat; trucks across long backgrounds.
- Motion: on threes (8 drawings a second), held poses 1 to 2 s, snap between poses.
- Texture: dry brush in fills: grain 2 to 6; colour offset 3 to 8 px from line.
- Type: hand-cut sans, letters rotated plus or minus 5 degrees, mixed sizes.

## Build it

### In a page

Draw in a HyperFrames page: each character as two SVG groups, colour fills and line art, with the fill group translated 3 to 8 px. A dry-brush texture made once in `sandbox.run` (Pillow streaks) clips into fills with `mix-blend-mode: multiply`. Step the timeline: quantise seek time to threes (`Math.floor(t * 8) / 8`) for character motion, leaving camera trucks smooth. Lock colours with `image.palette_lut`.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** charcoal line 15 to 20 % luma; cream 88 %; fills 40 to 75 %.
- **Palette and saturation:** saturation mean 22 to 50; palette count 8 to 24 (texture adds steps).
- **Texture and order:** grain 2 to 6; edges 3 to 7 %.
- **Apply with:** `web.capture`, `svg.render`, `sandbox.run`, `image.palette_lut`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Cool jazz and lounge: vibraphone, upright bass, brushed drums, flute; cartoon effects (slide whistle, boing) sparingly; 110 to 140 bpm swing; -14 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`web.capture`, `svg.render`, `sandbox.run`, `image.palette_lut`, `score.from_cuts`, `measure.grade`, `measure.layout`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Mid-century modern cartoon title card that settles in two seconds.",
  "style": "Mid-century modern cartoon",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` texture: grain 2 to 6 (flat vector reads under 1)"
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

24 fps playback, characters stepped on threes (8 a second), held poses 1 to 2 s with only mouth or one limb moving. Pose changes snap in 2 to 3 drawings; backgrounds truck smoothly at 24 fps.

## Production

This style follows the `hand-drawn-2d` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `animatic`, `cleanup`, `edit`, `sound`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Design characters from a few bold graphic shapes. | `web.capture`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `layout-bg` | Camera: flat; trucks across long backgrounds. | `puppet.from_layers`, `puppet.render` | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `key-animation` | Animate limited: reuse frames and repeat cycles instead of drawing every frame. | `image.boil`, `measure.motion`, `media.verify` | `measure.motion`: `measure.motion` shows held poses and stepped changes |
| `ink-paint` | Light: none; one flat shadow shape where needed. | `web.capture` | `measure.grade`: `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, ... |
| `compositing` | First and last frames from the First render world on `web.capture`, judged before the whole piece is made. | `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `grade-deliver` | Contrast: charcoal line 15 to 20 % luma; cream 88 %; fills 40 to 75 %. | `image.palette_lock`, `web.capture`, `svg.render`, `sandbox.run` | `image.palette_lock`: `image.palette_lock` reports no out-of-palette pixel before grain |

## Loop

**Look brief.** Mid-century modern cartoon adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes mid-century modern cartoon look right"}`; `docs_list {q: "what goes wrong with mid-century modern cartoon"}`; `docs_list {q: "how do I check mid-century modern cartoon is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` texture: grain 2 to 6 (flat vector reads under 1); `measure.grade` saturation mean 22 to 50 and every top colour within 8 % palette distance of the swatch; frames of a held pose are identical in `measure.visual`, and a move changes every third frame only.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` texture: grain 2 to 6 (flat vector reads under 1) · 2 texture on that still, check: `measure.grade` saturation mean 22 to 50 and every top colour within 8 % palette distance of the swatch · 3 motion at the look's own cadence, check: frames of a held pose are identical in `measure.visual`, and a move changes every third frame only · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "mid-century-modern-cartoon"` on each still; it checks dry brush in the fills (`texture.grain` 4.4 to 7.5); a few open charcoal lines, not dense script (`lines.density` at most 3). A take that fails it does not read as this style, however its colours look.
- `measure.grade` texture: grain 2 to 6 (flat vector reads under 1).
- `measure.grade` saturation mean 22 to 50 and every top colour within 8 % palette distance of the swatch.
- frames of a held pose are identical in `measure.visual`, and a move changes every third frame only.
- Against its nearest neighbour (flat-vector): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Smooth 60 fps tweening: step character time to threes.
- Fills exactly inside lines: offset the fill group.
- Gradients: use flat colour with dry brush only.

## Not available yet

- A step-time helper for page timelines; today the page quantises seek time itself.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: grain 2-6 3.36; sat 22-50 25.35; on_inks 1.29; against flat-vector palette distance 7.77 %, edges +5.34, grain +3.36 | poster frame: grain 2-6 3.75; sat 22-50 33.29; on_inks 1.23; against flat-vector palette distance 7.36 %, edges +8.63, grain +3.75.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/United_Productions_of_America
- https://en.wikipedia.org/wiki/Limited_animation
- https://en.wikipedia.org/wiki/Mid-century_modern

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Mid-century modern cartoon", "mid-century modern", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Signature: run `measure.grade` with `style: "mid-century-modern-cartoon"` on each still; it checks dry brush in the fills (`texture.grain` 4.4 to 7.5); a few open charcoal lines, not dense script (`lines.density` at most 3) · search: "mid century cartoon", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Limited animation short", "Overprint picture book"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/background.js`, `src/parts/character.js`, `src/parts/titles.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build background** on its own branch (`src/parts/background.js`: the flat background; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` texture: grain 2 to 6 (flat vector reads under 1) · search: "mid-century modern cartoon background"
6. **Build character** on its own branch (`src/parts/character.js`: the angular character; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` texture: grain 2 to 6 (flat vector reads under 1) · search: "mid-century modern cartoon character"
7. **Build titles** on its own branch (`src/parts/titles.js`: the titles; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` texture: grain 2 to 6 (flat vector reads under 1) · search: "mid-century modern cartoon titles"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lut`, `measure.layout`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Mid-century modern cartoon grade", "Mid-century modern cartoon sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`background` builds `src/parts/background.js`; `character` builds `src/parts/character.js`; `titles` builds `src/parts/titles.js` · merge order: background, then character, then titles; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette and overprint offset are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Limited animation short sub-look's values into `src/look.md`, take-b the Overprint picture book values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## Hand-drawn from clean vector art (svg2roughjs)

Draw the art as clean SVG, then load `vendor/svg2roughjs.umd.min.js` in a `web.capture` page and redraw it with `new svg2roughjs.Svg2Roughjs(target, svg2roughjs.OutputType.SVG)`, a fixed `seed` and a `roughConfig` (`roughness` about 1 to 2, `fillStyle: 'hachure'`), then `await sketch()`. Keep the seed fixed across the seek or the strokes boil; change it every few frames on purpose for a boiling-line look. Source: https://github.com/fskpf/svg2roughjs (MIT).
