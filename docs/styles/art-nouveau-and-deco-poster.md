---
name: art-nouveau-and-deco-poster
title: Art Nouveau and Deco poster
description: Lithograph posters of 1890 to 1940: whiplash curves and halo frames, or sunbursts and stepped geometry, muted inks, ornamental borders and tall display lettering.
aliases: art nouveau, vintage poster, vintage travel poster, lithograph poster, belle epoque poster, mucha style, psychedelic poster, retro travel poster, 新艺术运动, 复古海报, flowing vines, organic curves, 1900s poster
not: Bright modern flat illustration belongs to Flat vector; 80s neon and chrome belong to Retro 80s and 90s broadcast.
---

# Art Nouveau and Deco poster

Lithograph posters of 1890 to 1940: Art Nouveau's whiplash curves, halo frames and flowing hair, Art Deco's sunbursts, stepped forms and streamlines. Muted inks, brown keylines, ornamental borders and tall display lettering in a title band.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Art Nouveau panel.** A figure in a halo circle, whiplash hair and floral border, sage, ochre and dusty rose, brown keylines 2 to 4 px. Also called nouveau panel, mucha poster. Route: `svg.render` and on: svg.render > web.capture.
- **Art Deco travel poster.** A liner, train or skyline in stepped geometry, airbrushed gradients, sunburst rays, tall condensed sans at 10 to 20 % letter spacing. Also called deco travel poster, streamline poster. Route: `web.snapshot` and on: web.snapshot > web.capture.
- **Constructivist poster.** Red, black and cream, diagonals at 30 to 45 degrees, photo fragments in one ink, bold sans in blocks. Also called constructivism, soviet poster. Route: `svg.render` and on: svg.render > image.edit.
- **Psychedelic concert poster.** Melting lettering that fills its shape, vibrating complementary pairs at equal lightness, dense ornament. Also called 60s concert poster, fillmore poster. Route: `svg.render` and on: svg.render > web.capture.
- **National park screen print.** Four to six flat inks, landscape in layered silhouettes, a band of title lettering at the bottom. Also called park poster, wpa poster. Route: `svg.render` and on: svg.render > image.palette_lut.

## What makes it read

1. Portrait 2:3 composition with a central subject and a title band in the top or bottom 15 to 20 %.
2. Ornamental border or frame: florals and whiplash curves (Nouveau) or sunbursts and steps (Deco).
3. Keylines are dark brown, not black, 2 to 4 px.
4. Inks are muted: sage, ochre, dusty rose, teal, cream; gold for Deco.
5. Lithograph texture: paper grain and slight fading.
6. Display lettering drawn for the poster: tall, condensed or ornamental, generous spacing.
7. Figures are idealised and flat-shaded with one tone step.
8. Symmetry or a strong central axis.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Art Nouveau panel, Art Deco travel poster, Constructivist poster, Psychedelic concert poster, National park screen print).

- Palette: cream #EFE3C8, brown #4A3222, sage #8A9A5B, ochre #C99A3B, dusty rose #C97B6B, teal #2F5D62, gold #C9A227.
- Line: brown keyline 2 to 4 px; ornaments 1 to 2 px.
- Light: one flat tone step; Deco adds airbrush gradients.
- Camera: locked portrait frame; slow push-in 2 to 4 % over 6 s.
- Motion: ornaments draw on in 1 to 2 s; gold glint sweeps; long holds of 4 s or more.
- Texture: litho grain 3 to 6; slight fade.
- Type: a tall condensed Deco sans or an ornamental Nouveau display face, letter spacing 10 to 20 %.

## Build it

### In a page

Compose as inline SVG in a HyperFrames page at 2:3 (or 4:5 and 9:16 crops kept on the central axis). Draw ornaments as paths with `svg.strokes` for draw-on order; the halo is a circle with a radial pattern. Multiply a litho paper texture made once in `sandbox.run` and lower saturation by 10 to 20 %. Lock colours with `image.palette_lut` from the ink list.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** brown keyline at 20 to 25 % luma; cream 85 to 90 %; no pure black or white.
- **Palette and saturation:** saturation mean 20 to 40; the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours).
- **Texture and order:** grain 3 to 6; edges 3 to 7 %.
- **Apply with:** `svg.render`, `svg.strokes`, `web.capture`, `image.palette_lut`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Nouveau: harp, strings and waltz time; Deco: big-band swing, muted trumpet, a gramophone crackle; 90 to 130 bpm; -16 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`svg.render`, `svg.strokes`, `web.capture`, `web.snapshot`, `sandbox.run`, `image.palette_lut`, `measure.grade`, `measure.layout`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Art Nouveau and Deco poster title card that settles in two seconds.",
  "style": "Art Nouveau and Deco poster",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours)"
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

24 fps, slow and stately: one move at a time, eased in and out over 1 to 2 s. Hold each composition 4 s or more; ornaments grow along their paths, gold glints sweep in 1.5 s.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Decide which pole the request wants: flowing Nouveau line or geometric Deco. | `web.capture`, `image.palette_lock`, `measure.layout`, `measure.grade` | `image.palette_lock`: `image.palette_lock` reports no out-of-palette pixel |
| `images` | Light: one flat tone step; Deco adds airbrush gradients. | `web.capture`, `svg.render` | `measure.grade`: `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, ... |
| `proof` | First and last frames from the First render world on `web.capture`, judged before the whole piece is made. | `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Add paper and litho grain (`image.film_look`) and grow curves with `svg.strokes`. | `image.film_look`, `svg.strokes`, `svg.render`, `web.capture` | `measure.grade`: Signature: run `measure.grade` with `style: "art-nouveau-and-deco-poster"` on each still; it checks litho ... |

## Loop

**Look brief.** Art Nouveau and Deco poster adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes art nouveau and deco poster look right"}`; `docs_list {q: "what goes wrong with art nouveau and deco poster"}`; `docs_list {q: "how do I check art nouveau and deco poster is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours); `measure.grade` texture: grain 3 to 6; `measure.layout`: the title band sits in the top or bottom 20 % and every letter is inside the safe area.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours) · 2 texture on that still, check: `measure.grade` texture: grain 3 to 6 · 3 motion at the look's own cadence, check: `measure.layout`: the title band sits in the top or bottom 20 % and every letter is inside the safe area · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "art-nouveau-and-deco-poster"` on each still; it checks litho grain 3 to 6 (`texture.grain` 3 to 6.5); a brown keyline 2 to 4 px with ornament (`lines.width_px` 4 to 12). A take that fails it does not read as this style, however its colours look.
- `measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours).
- `measure.grade` texture: grain 3 to 6.
- `measure.layout`: the title band sits in the top or bottom 20 % and every letter is inside the safe area.
- Against its nearest neighbour (flat-vector): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Saturated modern colours: lower saturation and snap to the inks.
- Black keylines: use the brown.
- System fonts: draw or pick a period display face.

## Not available yet

- A period display face set in the library beyond one Deco sans.

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: sat 20-40 30.3; grain 3-6 3.23; top8>=60% 0.728; against flat-vector palette distance 10.31 %, edges +6.23, grain +3.23 | poster frame: sat 20-40 30.24; grain 3-6 3.23; top8>=60% 0.729; against flat-vector palette distance 10.27 %, edges +6.05, grain +3.23.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Art_Nouveau
- https://en.wikipedia.org/wiki/Art_Deco
- https://en.wikipedia.org/wiki/Lithography

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Art Nouveau and Deco poster", "art nouveau", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Signature: run `measure.grade` with `style: "art-nouveau-and-deco-poster"` on each still; it checks litho grain 3 to 6 (`texture.grain` 3 to 6.5); a brown keyline 2 to 4 px with ornament (`lines.width_px` 4 to 12) · search: "vintage poster", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Art Nouveau panel", "Art Deco travel poster"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/border.js`, `src/parts/figure.js`, `src/parts/lettering.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build border** on its own branch (`src/parts/border.js`: the ornamental frame; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `svg.strokes` · world `world_branch`, `world_change` · check: `measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours) · search: "art nouveau border"
6. **Build figure** on its own branch (`src/parts/figure.js`: the central figure and whiplash lines; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `svg.strokes` · world `world_branch`, `world_change` · check: `measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours) · search: "art nouveau figure"
7. **Build lettering** on its own branch (`src/parts/lettering.js`: the hand lettering; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `svg.strokes` · world `world_branch`, `world_change` · check: `measure.grade` saturation mean 20 to 40 and the top eight colours hold 60 % or more (litho grain spreads each ink over nearby 5-bit colours) · search: "art nouveau lettering"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lut`, `measure.layout`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Art Nouveau and Deco poster grade", "Art Nouveau and Deco poster sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`border` builds `src/parts/border.js`; `figure` builds `src/parts/figure.js`; `lettering` builds `src/parts/lettering.js` · merge order: border, then figure, then lettering; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette and line weight are trunk's `src/look.md`; a both-side clash in `index.html` is `take_both` in that layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Art Nouveau panel sub-look's values into `src/look.md`, take-b the Art Deco travel poster values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
