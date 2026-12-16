---
name: stained-glass-and-mosaic
title: Stained glass and mosaic
description: Pictures made of glowing jewel-tone cells held by thick black leads, or of small square tesserae in grout: church windows, lamp glass and floor mosaics.
aliases: stained glass, stained glass window, leaded glass, church window, tiffany glass, mosaic, mosaic tiles, tesserae, byzantine mosaic, roman mosaic, 彩色玻璃, 彩绘玻璃, 马赛克, church windows, glass pieces, lead lines
not: Clean flat shapes without leads belong to Flat vector; faceted 3D surfaces belong to Low-poly, voxel and PS1 retro.
---

# Stained glass and mosaic

Pictures made of glowing cells held by thick black leads, or of small tesserae set in grout. Each cell is one saturated colour, lighter at its centre as if lit from behind.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Gothic rose window.** Radial symmetry of 8, 12 or 16 petals, ruby and cobalt dominant, stone tracery as a grey frame outside the leads. Also called rose window, cathedral window. Route: `svg.render` and on: svg.render > web.capture.
- **Opalescent lamp glass.** Mottled cells with a two-colour swirl inside, copper-foil lines 3 to 4 px, dragonflies and flowers. Also called tiffany lamp, art glass. Route: `sandbox.run` and on: sandbox.run (Pillow) > image.palette_lut.
- **Roman floor mosaic.** Square tesserae 1 to 2 % of frame width in earth tones, 2 to 3 px warm grout, rows that follow outlines. Also called floor mosaic, opus tessellatum. Route: `sandbox.run` and on: sandbox.run (Pillow grid) > ffmpeg.run.
- **Byzantine gold mosaic.** Gold tesserae ground (#C9A227 to #E8C766 jitter), figures in deep blue and white, each tessera tilted so light glints across. Also called gold mosaic, byzantine icon. Route: `sandbox.run` and on: sandbox.run > web.capture.
- **Modern geometric glass.** Rectangles and triangles only, 4 jewel colours plus clear grey glass, straight leads 6 px. Also called geometric stained glass, mondrian glass. Route: `svg.render` and on: svg.render > web.capture.

## What makes it read

1. Every cell is held by a black lead line 6 to 10 px wide at 1080p; no two colours touch.
2. Cells are one saturated jewel colour each, 2 to 6 % of frame width.
3. Each cell glows: centre 15 to 25 % lighter than its rim.
4. Leads take 15 to 25 % of the pixels.
5. Shapes are simplified to what glass can be cut into: no deep concave curves.
6. Faces and hands are painted lines on a pale cell (grisaille), not shaded.
7. Mosaic variant: square tesserae with 2 to 3 px grout instead of leads.
8. Light, not the subject, moves: sweeps across the glass, flickers like daylight.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Gothic rose window, Opalescent lamp glass, Roman floor mosaic, Byzantine gold mosaic, Modern geometric glass).

- Palette: lead #1A1A1A, ruby #B3122E, cobalt #1F4FA8, emerald #12804A, amber #E8A317, violet #5B2A86, clear #C9D3D6.
- Line: leads 6 to 10 px, round joins.
- Light: back-lit: radial gradient in each cell, centre +15 to 25 % luma.
- Camera: flat and frontal; slow push-ins.
- Motion: cells assemble with 60 to 120 ms stagger; light sweeps every 4 to 8 s.
- Texture: seedy glass speckle at 1 to 2 %; grain 1 to 3.
- Type: a Gothic or uncial face set in its own leaded panel.

## Build it

### In a page

Make the cells from a drawing: a Voronoi or hand-drawn cell map in `sandbox.run` (Python, Pillow), fill each with the nearest jewel colour to the source, stroke all edges as leads, then add a per-cell radial gradient. In a page, each cell is an SVG path with a radial gradient fill and the leads are one stroked path above; a light sweep is a wide soft-light band moving across. Mosaics are a grid of squares whose rows follow the outline's distance field.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Voronoi panes in a page (d3-delaunay)

Lead lines and tiles from cells: seed 60 to 400 points (more for mosaic), make
`d3.Delaunay.from(points).voronoi([0, 0, width, height])` with `vendor/d3.min.js`, fill each `cellPolygon(i)` with
its pane colour and stroke the polygons 4 to 8 px dark for the lead (2 px grout for mosaic). Relax the points two or
three times toward their cell centroids (Lloyd) for even panes. The number of cells equals the number of points and
they tile the frame with no gap; keep the seed fixed so the panes hold still.

### Grade and finish

- **Contrast:** leads at 5 to 10 % luma; cell centres 55 to 80 %.
- **Palette and saturation:** saturation mean 55 or more; palette count 8 to 20 including glow steps.
- **Texture and order:** edges 6 to 12 %; dark (lead) share 15 to 25 %.
- **Apply with:** `sandbox.run`, `svg.render`, `web.capture`, `image.palette_lut`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Choir pads, organ and bells for church glass; glassy chimes and harp for lamp glass; reverb tails 3 to 5 s; 60 to 90 bpm; -16 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`sandbox.run`, `svg.render`, `web.capture`, `web.snapshot`, `image.palette_lut`, `measure.grade`, `measure.layout`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Stained glass and mosaic title card that settles in two seconds.",
  "style": "Stained glass and mosaic",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` texture: edges 6 to 12 % and the darkest 5-bit colour holds 15 to 25 % of pixels (the leads)"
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

30 fps, but the picture holds: cells build one by one, then only light moves (a sweep every 4 to 8 s, a 2 to 4 % flicker). Scene changes shatter or re-lead: cells fade to clear glass and re-colour over 1 s.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `sound`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Design a cartoon first, with large pieces following the subject's contours. | `web.capture`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Camera: flat and frontal; slow push-ins. | `measure.grade`, `svg.trace`, `sandbox.run` | `measure.grade`: `measure.grade` texture: edges 6 to 12 % and the darkest 5-bit colour holds 15 to 25 % of pixels (the leads). |
| `deliver` | Contrast: leads at 5 to 10 % luma; cell centres 55 to 80 %. | `measure.visual`, `media.verify`, `sandbox.run`, `svg.render` | `measure.visual`: `measure.visual` against the cartoon keeps the subject readable |

## Loop

**Look brief.** Stained glass and mosaic adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes stained glass and mosaic look right"}`; `docs_list {q: "what goes wrong with stained glass and mosaic"}`; `docs_list {q: "how do I check stained glass and mosaic is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` texture: edges 6 to 12 % and the darkest 5-bit colour holds 15 to 25 % of pixels (the leads); `measure.grade` saturation mean 55 or more; every top colour within 8 % palette distance of the jewel swatch.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` texture: edges 6 to 12 % and the darkest 5-bit colour holds 15 to 25 % of pixels (the leads) · 2 texture on that still, check: `measure.grade` saturation mean 55 or more · 3 motion at the look's own cadence, check: every top colour within 8 % palette distance of the jewel swatch · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `measure.grade` texture: edges 6 to 12 % and the darkest 5-bit colour holds 15 to 25 % of pixels (the leads).
- `measure.grade` saturation mean 55 or more.
- every top colour within 8 % palette distance of the jewel swatch.
- Against its nearest neighbour (flat-vector): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Thin leads read as flat vector: keep them 6 px or more at 1080p.
- Muddy glass from too many cell colours: snap cells to the jewel set.
- No glow: add the per-cell radial gradient before anything else.

## Not available yet

- A cut-line simplifier that rejects shapes glass cannot be cut into.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: edges 6-12 7.12; leads 15-25% 0.214; sat>=55 64.49; against flat-vector palette distance 45.02 %, edges +5.47, grain +0.2 | poster frame: edges 6-12 7.67; leads 15-25% 0.246; sat>=55 62.68; against flat-vector palette distance 42.38 %, edges +5.7, grain +0.19.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Stained_glass
- https://en.wikipedia.org/wiki/Mosaic
- https://en.wikipedia.org/wiki/Came_glasswork

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Stained glass and mosaic", "stained glass", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: `measure.grade` texture: edges 6 to 12 % and the darkest 5-bit colour holds 15 to 25 % of pixels (the leads) · search: "stained glass window", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Gothic rose window", "Roman floor mosaic"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/lead.js`, `src/parts/glass.js`, `src/parts/light.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build lead** on its own branch (`src/parts/lead.js`: the lead lines or grout; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` saturation mean 55 or more · search: "stained glass lead"
6. **Build glass** on its own branch (`src/parts/glass.js`: the glass or tile colours; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` saturation mean 55 or more · search: "stained glass glass"
7. **Build light** on its own branch (`src/parts/light.js`: back light and glow; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade` saturation mean 55 or more · search: "stained glass light"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lut`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Stained glass and mosaic grade", "Stained glass and mosaic sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`lead` builds `src/parts/lead.js`; `glass` builds `src/parts/glass.js`; `light` builds `src/parts/light.js` · merge order: lead, then glass, then light; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: cell size and palette are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Gothic rose window sub-look's values into `src/look.md`, take-b the Roman floor mosaic values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/d3/d3-delaunay (d3-delaunay, ISC: Voronoi cells, inside D3 7)

## Exact tilings (Tactile-JS)

For a periodic tiling, load `vendor/tactile.js` in a `type=module` script of a `web.capture` page: `new IsohedralTiling(tilingTypes[k])`, shape it with `setParameters` and its edge shapes, and fill the frame with `fillRegionBounds`. Every tile is exact, so there is no gap or overlap (checked: one tile's area times its aspects equals the period cell for all 81 types, within 4e-12). Animate the parameters from the seek time for a morphing pattern. Source: https://github.com/isohedral/tactile-js (BSD-3-Clause).
