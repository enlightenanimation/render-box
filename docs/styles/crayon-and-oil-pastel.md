---
name: crayon-and-oil-pastel
title: Crayon and oil pastel
description: Waxy crayon and oil-pastel strokes on toothy paper: bright colours, fills that let the paper show through, and a child's-drawing directness.
aliases: crayon, oil pastel, crayon drawing, crayola style, wax crayon, oil pastel, pastel drawing, kids drawing, childs drawing, child-like drawing, naive drawing, 蜡笔画, 油画棒, 儿童画, wax crayons, crayons, crayon drawings, colouring crayons, pastels, kid's drawing
not: Pencil, pen and marker lines belong to Hand-drawn sketch and doodle; wet washes belong to Painted, watercolour and matte.
---

# Crayon and oil pastel

Waxy strokes on toothy paper: bright crayon colours, scribbled fills that leave paper showing between strokes, wobbly outlines and a child's-drawing directness. It makes family, education and warm brand stories feel handmade.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Child's drawing.** Naive proportions, a sun in the corner with rays, ground as a green strip, fills 60 to 80 % covered. Also called kid art, child art. Route: `sandbox.run` and on: sandbox.run (Pillow strokes) > image.boil > ffmpeg.run.
- **Oil pastel on dark paper.** Charcoal or navy paper, full coverage, blended and smeared colour, white highlights laid last. Also called pastel on black. Route: `image.paint` and on: image.paint > image.boil.
- **Wax resist.** White or yellow crayon lines that a dark blue wash avoids; the wash pools around them. Also called crayon resist, wax and wash. Route: `sandbox.run` and on: sandbox.run > image.watercolour.
- **Kraft-paper crayon.** Brown kraft ground #C9A777, white and three crayon colours, strokes catch the paper's fibre. Also called brown paper drawing, kraft paper. Route: `sandbox.run` and on: sandbox.run > image.boil.
- **Crayon scribble titles.** Hand-printed capitals, each letter a different crayon colour, underline scribbles that draw on. Also called crayon lettering, scribble title. Route: `svg.strokes` and on: svg.strokes > image.boil.

## What makes it read

1. Strokes are waxy and broken: the paper's tooth breaks every stroke into flecks.
2. Fills are scribbled in one direction and leave 20 to 40 % of paper showing.
3. Outlines wobble, 4 to 8 px wide, and overshoot at corners.
4. Colours are a crayon box: bright, mostly primary and secondary, 8 to 12 of them.
5. Colours layer over each other rather than blend smoothly (except oil pastel).
6. Proportions are naive when the brief allows: big heads, simple houses, a corner sun.
7. The drawing is redrawn every few frames, so even a hold shimmers.
8. No perspective and no cast shadows.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Child's drawing, Oil pastel on dark paper, Wax resist, Kraft-paper crayon, Crayon scribble titles).

- Palette: paper #FFFDF6, red #E4352B, orange #F7941D, yellow #FFD200, green #3AA845, blue #1C75BC, purple #7F3F98, brown #8B5A2B, black #231F20.
- Line: 4 to 8 px waxy outline, broken by paper tooth.
- Light: none.
- Camera: flat; small handheld drift.
- Motion: redraw on threes (8 drawings a second); objects move in hops.
- Texture: paper tooth: edges 20 to 35 % (the tooth breaks every stroke), grain 3 to 6.
- Type: hand-printed capitals, letters uneven by 5 to 10 %.

## Build it

### In a page

For waxy outlines and one-direction scribbled fills drawn from stroke paths, `image.mypaint` paints with MyPaint's own brushes (`classic/pencil` or `deevad/2B_pencil`; an unknown name is refused with the list the image has): one stroke a path with pressure, the same strokes giving the same pixels, so a stroke-by-stroke reveal is the same file with more strokes each frame.

Draw strokes in `sandbox.run` (Python, Pillow): each stroke is a polyline with jitter, drawn as many thin lines masked by a paper-tooth noise texture so the wax skips; fills are hatches of such strokes at one angle with gaps. Then `image.boil` the frames so each held drawing has three tracings that cycle on threes. In a page, use an SVG `feTurbulence` plus `feComposite` mask on strokes for the tooth, or draw with p5.brush: load
`vendor/p5.brush.js` after `vendor/p5.min.js` on a `WEBGL` canvas, choose `brush.set("cpencil", colour, 2)` or
`"charcoal"` for waxy outlines and `brush.hatch(6, 30)` for one-direction scribbled fills, and call `randomSeed(n)`
inside the draw for each of the three tracings (n = 1, 2, 3 cycling on threes), so a hold shimmers the same way on
every render.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** paper 90 % luma or more; strokes 30 to 70 %.
- **Palette and saturation:** saturation mean 12 to 40 (paper holds most of the frame); palette count 10 to 40 (tooth makes in-between colours).
- **Texture and order:** edges 20 to 35 %; grain 3 to 6.
- **Apply with:** `sandbox.run`, `image.boil`, `image.paint` (oil pastel), `measure.grade`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Toy piano, ukulele, glockenspiel, hand claps and kids' voices; crayon scratch effects on draw-ons; 100 to 120 bpm; -14 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`sandbox.run`, `image.boil`, `image.paint`, `svg.strokes`, `web.capture`, `measure.grade`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Crayon and oil pastel title card that settles in two seconds.",
  "style": "Crayon and oil pastel",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` texture: edges 20 to 35 % and grain 3 to 6"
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

Played at 24 fps, drawn on threes (8 a second). Holds still shimmer through `image.boil` (three tracings). Moves are hops of 2 to 4 drawings, with squash on landing; draw-ons follow stroke order at about 600 px a second.

## Production

This style follows the `stop-motion` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `animatic`, `fabrication`, `rig-removal`, `edit`, `sound`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Choose a toothy paper texture and let the medium miss its valleys. | `web.capture`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `shoot` | Camera: flat; small handheld drift. | `web.capture`, `measure.visual`, `image.boil`, `measure.grade` | `measure.visual`: `measure.visual` between held frames is stable between boil steps |
| `grade-deliver` | Contrast: paper 90 % luma or more; strokes 30 to 70 %. | `measure.grain`, `media.verify`, `sandbox.run`, `image.boil` | `measure.grain`: paper shows through within stroked areas (`measure.grain`) |

## Loop

**Look brief.** Crayon and oil pastel adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes crayon and oil pastel look right"}`; `docs_list {q: "what goes wrong with crayon and oil pastel"}`; `docs_list {q: "how do I check crayon and oil pastel is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` texture: edges 20 to 35 % and grain 3 to 6; `measure.grade` saturation mean 12 to 40 (paper holds most of the frame); two frames of a held drawing differ (boil) by 2 to 8 % of pixels in `measure.visual`, two frames of the same tracing are identical.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` texture: edges 20 to 35 % and grain 3 to 6 · 2 texture on that still, check: `measure.grade` saturation mean 12 to 40 (paper holds most of the frame) · 3 motion at the look's own cadence, check: two frames of a held drawing differ (boil) by 2 to 8 % of pixels in `measure.visual`, two frames of the same tracing are identical · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "crayon-and-oil-pastel"` on each still; it checks white drawing paper (`luma.median` at least 95); a 4 to 8 px waxy outline (`lines.width_px` 4 to 12); paper tooth (`texture.grain` 2 to 6). A take that fails it does not read as this style, however its colours look.
- `measure.grade` texture: edges 20 to 35 % and grain 3 to 6.
- `measure.grade` saturation mean 12 to 40 (paper holds most of the frame).
- two frames of a held drawing differ (boil) by 2 to 8 % of pixels in `measure.visual`, two frames of the same tracing are identical.
- Against its nearest neighbour (hand-drawn-sketch-and-doodle): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Smooth digital fills: mask every stroke with paper tooth.
- Too clean outlines: add jitter of 1 to 2 px and overshoot.
- Boil too strong: keep three tracings and a wobble under 2 px.
- Boil too weak (under 2 % of pixels change from one tracing to the next): give each tracing its own stroke jitter and paper-tooth seed; an offset alone moves only the edges of a large fill. Step size: in a 640 by 360 take, each tenth of the tooth drawn from the tracing's own seed (the rest shared) changed about 1.7 % of pixels; aim at 5 % and set the share in one step, (5 - boil) / 17, the same way down when boil is over 8.
- Edges overshoot past 35 after a colour fix: tooth breaks every waxed area, so colour added for saturation brings edges with it. Fix colour first and size each step from the gap: in a 640 by 360 take, every tenth of the frame laid as a toothed colour field raised saturation mean about 4.6 and edges about 7 points; ground hatching at one line every 14 px raised edges about 9 points (and boil about 4 %). Aim saturation at about 16 and edges at the middle of the band (27 %): lay the colour, count the edges it brings, and hatch only the gap that is left.

## Not available yet

- A wax-stroke brush with pressure and tooth as one operation; today strokes are drawn in `sandbox.run`.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: grain 3-6 4.37; edges 20-35 28.76; sat 12-40 15.65; against hand-drawn-sketch-and-doodle palette distance 4.19 %, edges +17.37, grain +4.37 | poster frame: grain 3-6 4.38; edges 20-35 28.86; sat 12-40 15.7; against hand-drawn-sketch-and-doodle palette distance 4.2 %, edges +17.31, grain +4.38.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Crayon
- https://en.wikipedia.org/wiki/Oil_pastel
- https://en.wikipedia.org/wiki/Child_art

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Crayon and oil pastel", "crayon", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Signature: run `measure.grade` with `style: "crayon-and-oil-pastel"` on each still; it checks white drawing paper (`luma.median` at least 95); a 4 to 8 px waxy outline (`lines.width_px` 4 to 12); paper tooth (`texture.grain` 2 to 6) · search: "oil pastel", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Child's drawing", "Oil pastel on dark paper"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/paper.js`, `src/parts/strokes.js`, `src/parts/type.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build paper** on its own branch (`src/parts/paper.js`: the paper ground and its tooth; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.strokes`, `image.paint` · world `world_branch`, `world_change` · check: `measure.grade` texture: edges 20 to 35 % and grain 3 to 6 · search: "crayon paper"
6. **Build strokes** on its own branch (`src/parts/strokes.js`: the crayon strokes; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.strokes`, `image.paint` · world `world_branch`, `world_change` · check: `measure.grade` texture: edges 20 to 35 % and grain 3 to 6 · search: "crayon strokes"
7. **Build type** on its own branch (`src/parts/type.js`: hand-written words; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.strokes`, `image.paint` · world `world_branch`, `world_change` · check: `measure.grade` texture: edges 20 to 35 % and grain 3 to 6 · search: "crayon type"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.boil`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Crayon and oil pastel grade", "Crayon and oil pastel sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`paper` builds `src/parts/paper.js`; `strokes` builds `src/parts/strokes.js`; `type` builds `src/parts/type.js` · merge order: paper, then strokes, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: stroke width and colour set are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Child's drawing sub-look's values into `src/look.md`, take-b the Oil pastel on dark paper values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/acamposuribe/p5.brush (p5.brush, MIT: the page brushes)
- https://github.com/mypaint/libmypaint (libmypaint, ISC) and https://github.com/mypaint/mypaint-brushes (CC0-1.0): the stroke brushes
