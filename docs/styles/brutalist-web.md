---
name: brutalist-web
title: Brutalist web
description: Raw web pages as the picture: default system type, black borders, flat blocks of one clashing colour, hard offset shadows and instant state changes; brutalist and neo-brutalist web design used for indie brands and tool demos.
aliases: brutalist web, brutalist website, web brutalism, neo brutalism, neubrutalism, neo-brutalist ui, raw html look, anti design, default browser look, hard shadow ui, thick border ui, 粗野主义网页, 新粗野主义, 反设计, system fonts, ugly on purpose, anti-design, plain html
not: Words animated as the subject belong to Kinetic typography; a CRT, scanlines and glitches belong to Glitch, CRT and Y2K screen.
---

# Brutalist web

The page shows how it is made: system fonts, visible borders, blocks of flat colour, underlined links and states that change instantly. It reads as honest and loud, not polished.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Raw HTML document.** Times or default serif, blue underlined links, grey horizontal rules, no styling; the page as a document. Also called plain html look, default browser page. Route: `web.snapshot` > `measure.text_match`.
- **Neo-brutalist SaaS.** Cards with 3 px black borders and 8 px hard shadows on yellow, orange or mint blocks; chunky buttons that press down 4 px. Also called neubrutalism landing page, hard shadow cards. Route: `web.snapshot` > `web.capture`.
- **Marquee and ticker.** Bands of monospace text scrolling at a constant whole-pixel speed, black on a clash colour; loops when one repeat has passed. Also called scrolling ticker, marquee text band. Route: `web.capture` > `measure.visual`.
- **Terminal index page.** A monospace file listing with dates and sizes, links in blue, nothing else; a cursor jumps between rows. Also called directory listing look, index of page. Route: `web.capture` > `interactive.play`.
- **Anti-design poster.** Overlapping boxes, mixed system fonts at clashing sizes, text running off the edge on purpose; still readable headline. Also called anti design layout, chaotic web poster. Route: `web.snapshot` > `measure.text_match`.

## What makes it read

1. Borders 2 to 4 px solid black on every block; corner radius 0.
2. Type from the system stack: monospace or default serif and sans; one oversized headline at 15 to 25% of frame height; body at 16 px equivalent.
3. Palette of black, white and at most two flat clash colours (orange #FF4911, yellow #FFE14D) plus link blue #0000EE.
4. Neo-brutalist cards carry a hard shadow offset 6 to 8 px down and right, no blur.
5. No gradients, no blur, no rounded corners, no eased transitions.
6. Motion is cuts and steps: state changes in 0 frames, marquees at constant speed; 80% or more of frames identical to the previous one outside a marquee.

## Define the look first

- Typeface: system stack: a monospace (JetBrains Mono or Space Mono from the library, OFL) for body, and a default grotesque or serif at huge size for the headline.
- Palette: white #FFFFFF, black #000000, link blue #0000EE, orange #FF4911, yellow #FFE14D; at most two clash colours in one frame.
- Layout: visible boxes with 2 to 4 px borders, raw table or stacked blocks, overlapping allowed; hard shadows 6 to 8 px; corner radius 0.
- Motion: instant state changes (0 ms transitions), cursor jumps, a marquee at constant speed, hard cuts between pages.
- Camera: screen-flat; scroll in whole steps of 80 to 120 px.
- Texture: none; no gradient, no blur, no grain.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Black on white or black on clash colour at least 7:1.
- **Palette and saturation:** Three to five flat colours; saturation either near 0 (black and white) or full in the blocks.
- **Texture and order:** Sharp edges only; anti-aliased type is allowed, nothing else soft.
- **Measure:** `measure.grade`: palette colours 6 or fewer, grain under 1, palette distance to the swatch under 6; held frames 80% or more on `measure.visual` per frame (outside marquees).
- **Apply with:** `web.snapshot`, `web.capture`, `interactive.play`.

### Sound

- **Palette:** Dry interface sounds: hard clicks, beeps, keyboard; lo-fi or no music.
- **Tempo and rhythm:** Free; clicks sit on each state change.
- **Mix and effects:** Clicks loud and dry, no reverb; music sparse. -16 LUFS.
- **Made with:** `sound.design`, `mix.build`.

### Operations and skills used today

`web.snapshot`, `web.capture`, `interactive.play`, `measure.layout`, `measure.grade`, `measure.visual`, `measure.text_match`; library fonts (`library_search` kind font); skills `render-box-pages`, `render-box-read-text`.

### Worked source

A first-test source for this style is in `examples/common/grid/brutalist-web/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Brutalist web",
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

- `src/draw.py`: the program in `examples/common/grid/brutalist-web/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

30 fps. Nothing eases: a state change happens between two frames; a hover swaps colours in one frame; marquees move a whole number of pixels a frame; scroll jumps in steps. Hold each state at least 1 second so it can be read.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Start with left-aligned black text on white and add styling only to solve a problem. | `measure.layout`, `sandbox.run`, `measure.visual` | `measure.layout`: `measure.layout` finds no overflow at 360 px width |
| `images` | Check with `web.snapshot` at phone and desktop widths; record with `web.capture`. | `sandbox.run`, `web.snapshot`, `web.capture` | `measure.grade`: `measure.grade`: palette colours 6 or fewer, grain under 1, palette distance to the swatch under 6; held ... |
| `proof` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Keep images hard-edged, dithered when wanted (`image.dither`). | `image.dither`, `measure.grade`, `measure.visual`, `web.snapshot` | `measure.grade`: Signature: run `measure.grade` with `style: "brutalist-web"` on each still; it checks a pure white page ... |

No stage of this pipeline takes: Tempo and rhythm: Free; clicks sit on each state change. (`theme-tempo` in the studio pipeline); Palette: Dry interface sounds: hard clicks, beeps, keyboard; lo-fi or no music. (`score-sfx` in the studio pipeline); Mix and effects: Clicks loud and dry, no reverb; music sparse. -16 LUFS. (`mix` in the studio pipeline).

## Loop

**Look brief.** Brutalist web adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes brutalist web look right"}`; `docs_list {q: "what goes wrong with brutalist web"}`; `docs_list {q: "how do I check brutalist web is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: raw type stays black or white on its block, never over a second colour block.
- Signature: run `measure.grade` with `style: "brutalist-web"` on each still; it checks a pure white page (`clipped.white` 0.4 to 1); no grain (`texture.grain` at most 0.15); at most two clash colours (`hues.count` at most 2); black box borders (`lines.luma` at most 10). A take that fails it does not read as this style, however its colours look.
- `measure.layout` on the snapshot: blocks have borders, nothing overlaps text, radius 0 in the DOM styles.
- `measure.grade`: palette colours 6 or fewer, grain under 1.
- `measure.visual` per frame: at least 80% of frames unchanged from the previous outside a marquee band (cuts, not tweens).
- tesseract in `sandbox.run` reads the headline (`measure.text_match` scores a picture against a described subject and reads no letters).

Common failures:
- A CSS framework's rounded corners and transitions leak in: reset `border-radius: 0` and `transition: none`.
- Soft drop shadows: use an offset solid box with no blur.
- Three or more clash colours: keep two.

## Not available yet

- A DOM style audit as an operation (radius, transitions, shadows); today the page script reports its own computed styles.

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Brutalist_architecture (the name's origin)
- https://fonts.google.com/specimen/Space+Mono (SIL Open Font License)
- https://fonts.google.com/specimen/JetBrains+Mono (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Brutalist web", "brutalist web", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Signature: run `measure.grade` with `style: "brutalist-web"` on each still; it checks a pure white page (`clipped.white` 0.4 to 1); no grain (`texture.grain` at most 0.15); at most two clash colours (`hues.count` at most 2); black box borders (`lines.luma` at most 10) · search: "brutalist website", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Raw HTML document", "Neo-brutalist SaaS"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/layout.py`, `src/layers/content.py`, `src/layers/ticker.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build layout** on its own branch (`src/layers/layout.py`: the block grid and borders; rendered alone with the trunk's op and params) · ops `sandbox.run`, `web.capture` · world `world_branch`, `world_change` · check: `measure.layout` on the snapshot: blocks have borders, nothing overlaps text, radius 0 in the DOM styles · search: "brutalist web layout"
6. **Build content** on its own branch (`src/layers/content.py`: headings, body and buttons; rendered alone with the trunk's op and params) · ops `sandbox.run`, `web.capture` · world `world_branch`, `world_change` · check: `measure.layout` on the snapshot: blocks have borders, nothing overlaps text, radius 0 in the DOM styles · search: "brutalist web content"
7. **Build ticker** on its own branch (`src/layers/ticker.py`: the marquee and motion; rendered alone with the trunk's op and params) · ops `sandbox.run`, `web.capture` · world `world_branch`, `world_change` · check: `measure.layout` on the snapshot: blocks have borders, nothing overlaps text, radius 0 in the DOM styles · search: "brutalist web ticker"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout`, `measure.text_match`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Brutalist web grade", "Brutalist web sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`layout` builds `src/layers/layout.py`; `content` builds `src/layers/content.py`; `ticker` builds `src/layers/ticker.py` · merge order: layout, then content, then ticker; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: font and border width are trunk's `src/look.json`; a clash in shared text is `take_both` when keys differ, else `escalate`. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Raw HTML document sub-look's values into `src/look.json`, take-b the Neo-brutalist SaaS values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
## Exact grid sheets as SVG (satori)

For a style-guide sheet, card grid or UI board as vector, run a `sandbox.run` node script that imports satori from `/opt/tools/weblibs/node_modules/satori/dist/index.js`, builds rows of flex boxes with `gap` (satori has flexbox, not CSS grid) and a font read from `/usr/share/fonts` (TTF or OTF), and writes the SVG. Boxes land on whole pixels; check positions in the SVG against the stated grid. Source: https://github.com/vercel/satori (MPL-2.0).
