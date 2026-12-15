---
name: comic-book-and-ben-day
title: Comic book and Ben-Day
description: Printed comic pages: black brush keylines, flat process colours screened with Ben-Day dots, panels, gutters, balloons and sound-effect lettering.
aliases: ben-day dots, comic book style, comic book look, benday dots, comic panels, speech balloons, pop art dots, newsprint comic, superhero comic, four colour comic, motion comic look, 漫画书风格, 美漫风格, 波普网点, comic strip, comics, pop-art, comic style, superhero comic look
not: Smooth cel shading without dots or panels belongs to Toon and cel; one-ink dot screens without keylines belong to Dither, halftone, ASCII and 1-bit; clean unscreened line comics belong to Pen-and-ink and engraving.
---

# Comic book and Ben-Day

The look of a printed comic page: brush keylines in black, flat process colours whose tints are dot screens, panels separated by white gutters, balloons and loud lettering. It sells explainers, launches and stories that want energy and a narrator's voice.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Four-colour newsprint.** Yellowed paper #EFE0BC, the four process inks only, tints as 10 to 14 px dots at 45 degrees, plates misregistered 1 to 3 px. Also called golden age comic, vintage comic print. Route: `sandbox.run` and on: sandbox.run (Pillow plates) > image.dither > ffmpeg.run.
- **Pop-art blow-up.** One panel enlarged until dots are 20 to 40 px, three flat primaries, a 6 to 8 px keyline, a single thought balloon. Also called pop art comic, giant dots. Route: `svg.render` and on: svg.render > image.dither > media.transcode.
- **Black-and-white screentone.** Black ink on white with grey made only of dot tone (20, 40, 60 %), speed lines and focus lines, no colour. Also called manga tone. Route: `sandbox.run` and on: sandbox.run (Pillow) > image.dither (palette black and white) > ffmpeg.run.
- **Splash page.** One full-bleed panel with a hero pose, sound effect 20 to 25 % of frame height with a 8 px black outline and a drop shadow plate. Also called splash page, full page panel. Route: `web.snapshot` and on: web.snapshot > web.capture.
- **Three-panel strip.** Three equal panels in a row, setup, turn and punch, 12 px gutters, square balloons with tails, one beat per panel held 2 s. Also called comic strip, gag strip. Route: `web.capture` and on: web.capture.

## What makes it read

1. Every shape has a black brush keyline, 3 to 5 px at 1080p, thicker on the shadow side.
2. Colours are flat process inks: cyan, magenta, yellow and black, and their overprints.
3. Tints are dot screens, never gradients: Ben-Day dots of one size in a tint area.
4. The frame is cut into panels with white gutters of 10 to 16 px.
5. Words live in balloons with tails and in sound-effect lettering, all caps.
6. Shadows are solid black shapes (spot blacks), not soft shading.
7. Paper shows: newsprint cream or white, never pure screen black.
8. Camera moves stay inside a panel; changes of scene cut on a panel border.

## Define the look first

Write these values in `src/look.md` and the hex values in `look.json`; keep a default only when the request does not contradict it, and name the sub-look (Four-colour newsprint, Pop-art blow-up, Black-and-white screentone, Splash page, Three-panel strip).

- Palette: paper #F5EBD7, black #111111, cyan #00A0DC, magenta #E5007E, yellow #FFE500, red #E2231A. Write them in `look.json`.
- Line: black brush keyline 3 to 5 px, tapered ends.
- Light: none; spot blacks for shadow, one dot tint for half-tone.
- Camera: flat; pans and pushes of 2 to 5 % inside a panel.
- Motion: on twos (12 drawings a second) for figures; panel holds 1.5 to 3 s.
- Texture: Ben-Day dots at 8 to 14 px pitch, screen angle 45 degrees (15 for cyan).
- Type: hand-lettered all caps: balloon text 3.5 to 4.5 % of frame height; sound effects 15 to 25 % with a 6 to 10 px black outline.

## Build it

### In a page

Draw panels as inline SVG in a HyperFrames page: one `<g>` a panel with a `clipPath`, a keyline stroke and flat fills. Make dot tints with an SVG `<pattern>` of circles (radius in proportion to the tint) or, for rasters, run `image.dither` with the six inks as `palette`. For 3D sets render Blender with Freestyle or `blender.lineart_svg` keylines and a two-step toon ramp, then screen the light step with dots. Balloons are SVG paths with a tail; letters come from the library's comic face, never a system font.

Check with `web.snapshot` at three times (one call with items), then `web.capture` once.

### Grade and finish

- **Contrast:** black keylines and spot blacks at 0 to 5 % luma; paper above 85 %.
- **Palette and saturation:** the six inks; palette count after 5-bit quantising 6 to 12; every top colour within 6 % palette distance of the ink swatch.
- **Texture and order:** edges (measure.grade texture) 5 % or more from keylines and dots; grain under 2.
- **Apply with:** `image.palette_lut` (six inks), `image.dither`, `web.capture`.
- **Measure:** `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, with the ink swatch as reference, the palette distance; the values above are stated in those readings.

### Sound

Punchy and literal: orchestral hits or surf-rock guitar, a whoosh on every panel change, spoken sound effects matched to the lettering (`sound.design`), 110 to 130 bpm, -14 LUFS. Made with `music.midi` + `music.render`, `sound.design`, `mix.build`.

### Operations and skills used today

`web.capture`, `web.snapshot`, `svg.render`, `image.dither`, `image.palette_lut`, `blender.render`, `blender.lineart_svg`, `measure.grade`, `measure.layout`; skills `render-box-pages`, `render-box-timefunc`.

### First render

The smallest source-only world that shows this look. It has not been run as a world; the style's two takes were drawn and judged (see Not verified).

```json
{
  "goal": "One Comic book and Ben-Day title card that settles in two seconds.",
  "style": "Comic book and Ben-Day",
  "checks": [
    "60 frames at 512 by 512",
    "two captures of the page are identical frame for frame",
    "`measure.grade` palette: 12 or fewer colours and top colours within 6 % palette distance of the ink swatch"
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

12 fps for drawn figures, 24 fps for camera moves across a held panel. Each panel holds 1.5 to 3 s; a reading takes a beat of 0.3 s per word of balloon text. Impacts get 2 to 4 frames of a white flash panel and a 3 % shake.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Ink heavier on the shadow side and thinner for inner detail, spot solid blacks, then flat colour in few inks. | `glsl.render`, `measure.layout`, `web.capture` | `measure.layout`: `measure.layout` finds balloons inside their panels |
| `images` | Light: none; spot blacks for shadow, one dot tint for half-tone. | `web.capture`, `image.shadow_threshold` | `measure.grade`: `measure.grade` reports palette (5-bit colours, the top sixteen with shares), texture (edges and grain) and, ... |
| `proof` | First and last frames from the First render world on `web.capture`, judged before the whole piece is made. | `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Contrast: black keylines and spot blacks at 0 to 5 % luma; paper above 85 %. | `measure.visual`, `image.palette_lut`, `image.dither`, `web.capture` | `measure.visual`: dot pitch is constant between frames (`measure.visual` on a static panel) |

## Loop

**Look brief.** Comic book and Ben-Day adds these lines to `src/look.md`, each with a value: palette, line, light, camera, motion, texture, type. The defaults are under Define the look first.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes comic book and ben-day look right"}`; `docs_list {q: "what goes wrong with comic book and ben-day"}`; `docs_list {q: "how do I check comic book and ben-day is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` palette: 12 or fewer colours and top colours within 6 % palette distance of the ink swatch; `measure.grade` texture: edges 5 % or more (keylines and dots); `measure.layout` on the SVG: every balloon inside its panel and no lettering outside the safe area.
**Ladder.** 1 one still with the palette and line only, check: `measure.grade` palette: 12 or fewer colours and top colours within 6 % palette distance of the ink swatch · 2 texture on that still, check: `measure.grade` texture: edges 5 % or more (keylines and dots) · 3 motion at the look's own cadence, check: `measure.layout` on the SVG: every balloon inside its panel and no lettering outside the safe area · 4 grade and finish, check: every earlier check still passes. Use the lowest rung that meets the request. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- `measure.grade` palette: 12 or fewer colours and top colours within 6 % palette distance of the ink swatch.
- `measure.grade` texture: edges 5 % or more (keylines and dots).
- `measure.layout` on the SVG: every balloon inside its panel and no lettering outside the safe area.
- Against its nearest neighbour (toon-and-cel): the same brief in both looks sits at least 8 % apart in `measure.grade` palette distance, or apart by the texture reading this page states.

Common failures:
- Gradients creep in from a renderer: snap to the inks with `image.palette_lut` and screen tints with `image.dither`.
- Dots too small to survive encoding: keep the pitch at 8 px or more at 1080p.
- Balloons cover faces: place them in the panel's top third, tails pointing at the mouth.

## Not available yet

- A dot-screen shader for Blender (a Freestyle plus compositor node group exists in tutorials only).

Not verified for this page:

- Two takes (a title card and a poster frame, 480 by 270) were drawn from this page's values with Pillow code of the kind `sandbox.run` runs, and judged with the `measure.grade` reader of palette and texture; both passed in the third round, and the stated values above are the ones they were read against. title card: on_inks 0.97; edges>=5 5.14; grain<2 0.0; against toon-and-cel palette distance 9.81 %, edges +2.56, grain +0.0 | poster frame: on_inks 0.98; edges>=5 8.93; grain<2 0.0; against toon-and-cel palette distance 10.15 %, edges +5.51, grain +0.0.
- Nothing went through `web.capture` or Blender, and the sound lines are starting values.

## Sources

- https://en.wikipedia.org/wiki/Ben-Day_dots
- https://en.wikipedia.org/wiki/Comics
- https://en.wikipedia.org/wiki/Halftone

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`) once · search: "Comic book and Ben-Day", "ben-day dots", "world.render.json"
2. **Fix the look** (write palette, line, light, camera, motion, texture, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: `measure.grade` palette: 12 or fewer colours and top colours within 6 % palette distance of the ink swatch · search: "comic book style", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Four-colour newsprint", "Black-and-white screentone"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/panel1.js`, `src/parts/panel2.js`, `src/parts/panel3.js`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build panel-1** on its own branch (`src/parts/panel1.js`: panel one: art, dots and balloon; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `image.dither` · world `world_branch`, `world_change` · check: `measure.grade` texture: edges 5 % or more (keylines and dots) · search: "comic book panel 1"
6. **Build panel-2** on its own branch (`src/parts/panel2.js`: panel two; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `image.dither` · world `world_branch`, `world_change` · check: `measure.grade` texture: edges 5 % or more (keylines and dots) · search: "comic book panel 2"
7. **Build panel-3** on its own branch (`src/parts/panel3.js`: panel three; rendered alone with the trunk's op and params) · ops `web.capture`, `svg.render`, `image.dither` · world `world_branch`, `world_change` · check: `measure.grade` texture: edges 5 % or more (keylines and dots) · search: "comic book panel 3"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `image.palette_lut`, `measure.layout`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Comic book and Ben-Day grade", "Comic book and Ben-Day sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`panel-1` builds `src/parts/panel1.js`; `panel-2` builds `src/parts/panel2.js`; `panel-3` builds `src/parts/panel3.js` · merge order: panels in reading order, 1, 2, 3; check the gutters after each; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: gutters, page size and dot screen are trunk's `src/look.md`; a balloon both panels moved is decided by reading order (`take_both` only if they no longer overlap). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Four-colour newsprint sub-look's values into `src/look.md`, take-b the Black-and-white screentone values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
