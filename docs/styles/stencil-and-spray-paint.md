---
name: stencil-and-spray-paint
title: Stencil and spray paint
description: Street art on a wall: layered cut stencils with soft overspray, drips, bridged letters and graffiti pieces in a few hot spray colours.
aliases: stencil art, spray paint, spray painted, graffiti, graffiti style, street art, urban art, wall mural, wildstyle, paste-up, wheatpaste, 街头艺术, 喷漆模板, stencils, spray-painted, spray can, graffiti wall, murals
not: Clean flat screen prints without wall or overspray belong to Limited palette and noir; torn paper and collage belong to Paper, collage, clay and stop-motion.
---

# Stencil and spray paint

Street art: layered cut stencils sprayed on a wall, hard edges with a soft overspray halo, paint drips, stencil letters with bridges, and graffiti pieces in a few hot colours on concrete or brick.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Two-layer political stencil.** Black layer and one accent layer on grey concrete, a slogan in bridged stencil capitals, one or two drips. Also called political stencil, protest stencil. Route: `sandbox.run` and on: sandbox.run (Pillow layers) > ffmpeg.run.
- **Wildstyle piece.** Interlocking letters with arrows, two-colour fade fills, a 3D block shadow and white highlights, an outline in a contrasting colour. Also called graffiti piece. Route: `svg.render` and on: svg.render > image.edit.
- **Paste-up poster.** A printed poster pasted on brick with wrinkles, torn corners and glue sheen, partly painted over. Also called wheatpaste poster. Route: `image.torn_edge` and on: image.torn_edge > image.edit.
- **Throw-up bubble letters.** Two-colour bubble letters, quick fill with visible spray passes, thick outline, done in one pass. Also called throw-up, bubble letters. Route: `svg.render` and on: svg.render > sandbox.run.
- **Roller mural.** Large flat roller fields with brushed edges and spray detail, 4 to 6 colours, the wall's texture through every field. Also called street mural. Route: `sandbox.run` and on: sandbox.run > web.capture.

## What makes it read

1. The ground is a wall: concrete, brick or plaster texture shows through every colour.
2. Shapes are stencil cut: hard edges with islands held by bridges.
3. Every edge has a soft overspray halo of 4 to 12 px.
4. One to three drips a shape, 2 to 4 % of frame height long.
5. Two to four spray colours: black, white and one or two hot accents.
6. Layers sit on top of each other, slightly misaligned (2 to 6 px).
7. Letters are stencil capitals with gaps, or graffiti letters with outlines and shadows.
8. Light is the street's: flat daylight or a sodium-lamp night.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Two-layer political stencil, Wildstyle piece, Paste-up poster, Throw-up bubble letters, Roller mural).

- Palette: concrete #8C8A85, black #0D0D0D, white #F2F2F2, hot pink #FF2E63, yellow #F9D71C.
- Line: no strokes; edges are cut, with an overspray halo.
- Light: flat daylight; optional night with one warm lamp gradient.
- Camera: handheld drift of 0.3 % of frame; slow dolly along the wall.
- Motion: each layer sprays on in 0.3 to 0.6 s, holds 2 s; stop-motion 12 fps.
- Texture: wall grain 3 to 8; edges 4 to 8 %.
- Type: stencil sans capitals with bridges, or a hand-made graffiti piece.

## Build it

### In a page

For sprayed fills and drips along stencil edges drawn from stroke paths, `image.mypaint` paints with MyPaint's own brushes (`deevad/spray` or `deevad/airbrush`; an unknown name is refused with the list the image has): one stroke a path with pressure, the same strokes giving the same pixels, so a stroke-by-stroke reveal is the same file with more strokes each frame.

Make the wall once in `sandbox.run` (Pillow noise, brick courses as offset rectangles). Each stencil layer is a mask: fill with the spray colour, add a Gaussian-blurred copy at 30 to 50 % for overspray, multiply by the wall texture, and add drips as thin vertical shapes with a round end. Reveal a layer by sweeping a soft mask with spray dots ahead of it. In a page, layers are SVG masks with `feGaussianBlur` halos over a wall bitmap.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** black layers 5 to 10 % luma; wall 45 to 60 %.
- **Palette and saturation:** palette count 8 to 30 (wall texture); accents at 60 % saturation or more in 5 to 20 % of pixels.
- **Texture and order:** grain 3 to 8; edges 4 to 8 %.
- **Apply with:** `sandbox.run`, `image.torn_edge`, `image.palette_lut`, `measure.grade`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Hip-hop beats 85 to 95 bpm or boom bap, spray-can rattle and hiss on every layer, city ambience, vinyl scratches on cuts; -14 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`sandbox.run`, `svg.render`, `web.capture`, `image.torn_edge`, `image.palette_lut`, `measure.grade`, `measure.layout`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Stencil and spray paint title card that settles in two seconds.",
  "style": "Stencil and spray paint",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` texture: grain 3 to 8 and edges 4 to 8 %"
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

12 fps stop-motion pacing for reveals (a layer in 4 to 7 frames), 24 fps for camera drift. Hold each finished layer 2 s; the camera never stops drifting.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `sound`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Choose a subject with a strong silhouette. | `web.capture`, `image.palette_lock`, `measure.layout`, `svg.trace` | `image.palette_lock`: `image.palette_lock` reports only the declared paints and wall |
| `animation` | Camera: handheld drift of 0.3 % of frame; slow dolly along the wall. | `web.capture`, `image.mypaint` | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `deliver` | Contrast: black layers 5 to 10 % luma; wall 45 to 60 %. | `measure.visual`, `sandbox.run`, `image.torn_edge`, `image.palette_lut` | `measure.visual`: `measure.visual` against the threshold source keeps the subject within tolerance |

## Loop

**Look brief.** Stencil and spray paint adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes stencil and spray paint look right"}`; `docs_list {q: "what goes wrong with stencil and spray paint"}`; `docs_list {q: "how do I check stencil and spray paint is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` texture: grain 3 to 8 and edges 4 to 8 %; accent colours (saturation 60 or more) hold 5 to 20 % of pixels; `measure.layout` on the SVG: stencil letters inside the safe area and none closer than 3 % to the wall's edge.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` texture: grain 3 to 8 and edges 4 to 8 % · 2 texture on that still, check: accent colours (saturation 60 or more) hold 5 to 20 % of pixels · 3 motion at the look's own cadence, check: `measure.layout` on the SVG: stencil letters inside the safe area and none closer than 3 % to the wall's edge · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `measure.grade` texture: grain 3 to 8 and edges 4 to 8 %.
- accent colours (saturation 60 or more) hold 5 to 20 % of pixels.
- `measure.layout` on the SVG: stencil letters inside the safe area and none closer than 3 % to the wall's edge.
- Against its nearest neighbour (limited-palette-and-noir): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Clean vector look: add overspray halo and multiply by the wall.
- Islands fall out of letters: add bridges to every closed counter (O, A, B, R).
- Accent over 20%: keep the hot colour to one element (the word or the step's highlight); panels and grounds stay wall grey.
- Too many colours: two to four sprays only.

## Not available yet

- A stencil-bridging tool that adds bridges to closed shapes automatically.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: grain 3-8 3.28; edges 4-8 5.82; accent 5-20% 0.12; against limited-palette-and-noir palette distance 25.25 %, edges +3.28, grain -0.47 | poster frame: grain 3-8 3.36; edges 4-8 5.92; accent 5-20% 0.12; against limited-palette-and-noir palette distance 25.27 %, edges +3.35, grain -0.39.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Stencil_graffiti
- https://en.wikipedia.org/wiki/Graffiti
- https://en.wikipedia.org/wiki/Aerosol_paint

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Stencil and spray paint", "stencil art", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: `measure.grade` texture: grain 3 to 8 and edges 4 to 8 % · search: "spray paint", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Two-layer political stencil", "Paste-up poster"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/wall.js`, `src/parts/stencil.js`, `src/parts/spray.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build wall** on its own branch (`src/parts/wall.js`: the wall; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: accent colours (saturation 60 or more) hold 5 to 20 % of pixels · search: "stencil wall"
6. **Build stencil** on its own branch (`src/parts/stencil.js`: the stencil layers; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: accent colours (saturation 60 or more) hold 5 to 20 % of pixels · search: "stencil stencil"
7. **Build spray** on its own branch (`src/parts/spray.js`: overspray and drips; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: accent colours (saturation 60 or more) hold 5 to 20 % of pixels · search: "stencil spray"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.torn_edge`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Stencil and spray paint grade", "Stencil and spray paint sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`wall` builds `src/parts/wall.js`; `stencil` builds `src/parts/stencil.js`; `spray` builds `src/parts/spray.js` · merge order: wall, then stencil, then spray; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: paint colours are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Two-layer political stencil sub-look's values into `src/look.md`, take-b the Paste-up poster values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/mypaint/libmypaint (libmypaint, ISC) and https://github.com/mypaint/mypaint-brushes (CC0-1.0): the stroke brushes
