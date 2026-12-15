---
name: illuminated-manuscript-and-gold-leaf
title: Illuminated manuscript and gold leaf
description: Medieval book pages: vellum, blackletter script, illuminated drop capitals, vine borders with marginal creatures, lapis and vermilion, and burnished gold that glints.
aliases: medieval manuscript, illuminated manuscript, book of hours, gold leaf, gilded letters, illuminated letter, drop cap illumination, medieval art, celtic knotwork, insular art, persian miniature, 泥金装饰手抄本, 中世纪手抄本, 烫金, gilded, monastery, medieval book, gold letters, calligraphy
not: Hatching and engraved line belong to Pen-and-ink and engraving; posters with ornament belong to Art Nouveau and Deco poster.
---

# Illuminated manuscript and gold leaf

Medieval book pages: vellum, ruled blackletter script, illuminated drop capitals, vine borders with marginal creatures, flat lapis and vermilion, and burnished gold leaf that glints as the light moves.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Gothic book of hours.** Two columns of textura script, ivy-leaf border, a miniature scene in a gold frame, gold ground behind figures. Also called gothic manuscript. Route: `svg.render` and on: svg.render > web.capture.
- **Insular knotwork page.** Interlace bands over and under, spirals and animal heads, red dot outlines, no gold. Also called carpet page. Route: `sandbox.run` and on: sandbox.run (knot tiles) > svg.render.
- **Persian miniature.** High viewpoint, patterned carpets and tiles, turquoise and lapis with gold sky, text panels in the frame. Also called persian painting, mughal miniature. Route: `svg.render` and on: svg.render > web.capture.
- **Marginalia creatures.** Small odd creatures and knights in the margins, ink with light colour washes, the text block untouched. Also called marginalia, drolleries. Route: `svg.strokes` and on: svg.strokes > web.capture.
- **Medieval map.** Round world map with east at the top, sea monsters, cities as towers, red and green inks with gold. Also called mappa mundi, old world map. Route: `svg.render` and on: svg.render > image.edit.

## What makes it read

1. The ground is vellum: warm cream with faint grain and ruling lines.
2. Text is blackletter or uncial script in ruled columns.
3. An illuminated capital 3 to 6 lines tall opens the text.
4. Borders of vines, leaves and creatures run along two or more edges.
5. Gold leaf holds 8 to 20 % of the page and glints with moving light.
6. Pigments are flat: lapis ultramarine, vermilion, verdigris, with white highlights.
7. Figures are flat, outlined in ink, set on gold or patterned grounds.
8. Pages turn; nothing uses perspective depth.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Gothic book of hours, Insular knotwork page, Persian miniature, Marginalia creatures, Medieval map).

- Palette: vellum #EADBB8, ink #2B1D14, lapis #26428B, vermilion #C63D2F, verdigris #3E8E7E, gold #D4AF37, white #F7F1E1.
- Line: ink 1.5 to 3 px; gold outlined in dark ink.
- Light: flat pigments; gold carries a moving specular band.
- Camera: page-on, or a slow tilt over an open book.
- Motion: script writes at about 6 letters a second; vines grow along paths in 2 s; glint sweeps in 2 to 3 s; page turns every 6 to 8 s.
- Texture: vellum grain 3 to 6; edges 10 to 20 % (dense script).
- Type: a blackletter (textura) or uncial face from the library; Roman capitals for headings. For the text hand, Junicode 2 is in the image itself (`font-family: 'Junicode'`, OFL; Blender takes its file from `fc-list : family file | grep Junicode`): it carries medieval letters, abbreviation marks and its OpenType features (`font-feature-settings: "ss01"` and friends). Check that every glyph of the test line exists before you render: a missing one falls back to another face.

## Build it

### In a page

Lay out the page as SVG in a HyperFrames page: ruled text block, drop capital, border paths. Gold is a fill with a linear gradient whose bright band's offset is driven by the timeline (the glint). Script writes on with `svg.strokes` from the letter outlines; vines grow with `stroke-dashoffset`. Vellum texture comes from `sandbox.run` once. For a book in 3D, render a page-turn in Blender with the page as an image texture.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** ink at 10 to 15 % luma; vellum 80 to 88 %; gold 60 to 85 % as it glints.
- **Palette and saturation:** palette count 8 to 20; gold-coloured pixels 8 to 20 %.
- **Texture and order:** grain 3 to 6; edges 10 to 20 %.
- **Apply with:** `svg.render`, `svg.strokes`, `web.capture`, `image.palette_lut`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Plainchant, lute, recorder and hurdy-gurdy; quill scratching on write-ons; page-turn foley; 60 to 90 bpm or free time; long cathedral reverb; -16 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`svg.render`, `svg.strokes`, `web.capture`, `sandbox.run`, `blender.render`, `image.palette_lut`, `measure.grade`, `measure.text_match`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Illuminated manuscript and gold leaf title card that settles in two seconds.",
  "style": "Illuminated manuscript and gold leaf",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top"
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

24 fps, slow: writing and growing are the motion. One glint every 3 to 5 s; a page turn takes 1.2 s with a hold of 6 to 8 s per page.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Rule the page with a straightedge before writing: text block, margins, large initial and border. | `web.capture`, `measure.layout`, `measure.grade` | `measure.layout`: `measure.layout` keeps the text block inside the margins |
| `images` | Light: flat pigments; gold carries a moving specular band. | `web.capture`, `measure.visual`, `glsl.render`, `blender.render` | `measure.visual`: gold regions change brightness as the light moves (`measure.visual` between frames) |
| `proof` | First and last frames from the First render world on `web.capture`, judged before the whole piece is made. | `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Contrast: ink at 10 to 15 % luma; vellum 80 to 88 %; gold 60 to 85 % as it glints. | `svg.render`, `svg.strokes`, `web.capture`, `image.palette_lut` | `measure.grade`: Signature: run `measure.grade` with `style: "illuminated-manuscript-and-gold-leaf"` on each still; it checks ... |

## Loop

**Look brief.** Illuminated manuscript and gold leaf adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes illuminated manuscript and gold leaf look right"}`; `docs_list {q: "what goes wrong with illuminated manuscript and gold leaf"}`; `docs_list {q: "how do I check illuminated manuscript and gold leaf is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top; `measure.grade` texture: grain 3 to 6 and edges 10 to 20 %; tesseract in `sandbox.run` reads every heading in the final frame (`measure.text_match` scores a picture against a described subject and reads no letters).
**Ladder.** 1 one still with the palette and line only, check: gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top · 2 texture on that still, check: `measure.grade` texture: grain 3 to 6 and edges 10 to 20 % · 3 motion at the look's own cadence, check: tesseract in `sandbox.run` reads every heading in the final frame (`measure.text_match` scores a picture against a described subject and reads no letters) · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "illuminated-manuscript-and-gold-leaf"` on each still; it checks vellum grain (`texture.grain` 3.3 to 6); ink keylines and dense script (`lines.density` 3 to 12); a vellum page, not white paper (`luma.median` at least 78). A take that fails it does not read as this style, however its colours look.
- gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top.
- `measure.grade` texture: grain 3 to 6 and edges 10 to 20 %.
- tesseract in `sandbox.run` reads every heading in the final frame (`measure.text_match` scores a picture against a described subject and reads no letters).
- Against its nearest neighbour (pen-and-ink-and-engraving): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Flat yellow instead of gold: drive a moving bright band across the gold fill.
- Script illegible at delivery size: keep body text at 3 % of frame height or more.
- Modern white paper: use the vellum ground and grain.

## Not available yet

- A knotwork generator that weaves over-under bands from a grid; today tiles are drawn in `sandbox.run`.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: gold 8-20% 0.157; grain 3-6 3.75; edges 10-20 19.0; against pen-and-ink-and-engraving palette distance 12.5 %, edges -11.4, grain +3.75 | poster frame: gold 8-20% 0.157; grain 3-6 3.75; edges 10-20 18.99; against pen-and-ink-and-engraving palette distance 12.98 %, edges -6.49, grain +3.75.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Illuminated_manuscript
- https://en.wikipedia.org/wiki/Gilding
- https://en.wikipedia.org/wiki/Blackletter

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Illuminated manuscript and gold leaf", "medieval manuscript", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Signature: run `measure.grade` with `style: "illuminated-manuscript-and-gold-leaf"` on each still; it checks vellum grain (`texture.grain` 3.3 to 6); ink keylines and dense script (`lines.density` 3 to 12); a vellum page, not white paper (`luma.median` at least 78) · search: "illuminated manuscript", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Gothic book of hours", "Insular knotwork page"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/border.js`, `src/parts/initial.js`, `src/parts/text.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build border** on its own branch (`src/parts/border.js`: the border and knotwork; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `svg.strokes` · world `world_branch`, `world_change` · check: gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top · search: "illuminated manuscript border"
6. **Build initial** on its own branch (`src/parts/initial.js`: the illuminated initial and gold; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `svg.strokes` · world `world_branch`, `world_change` · check: gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top · search: "illuminated manuscript initial"
7. **Build text** on its own branch (`src/parts/text.js`: the text block; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `svg.strokes` · world `world_branch`, `world_change` · check: gold-coloured pixels (near #D4AF37) hold 8 to 20 % in `measure.grade` palette top · search: "illuminated manuscript text"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lut`, `measure.grade`, `measure.text_match` · world `world_change` · check: every item under Checks, legible text included · search: "Illuminated manuscript and gold leaf grade", "Illuminated manuscript and gold leaf sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`border` builds `src/parts/border.js`; `initial` builds `src/parts/initial.js`; `text` builds `src/parts/text.js` · merge order: border, then initial, then text; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: page size, ruling and gold are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Gothic book of hours sub-look's values into `src/look.md`, take-b the Insular knotwork page values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
