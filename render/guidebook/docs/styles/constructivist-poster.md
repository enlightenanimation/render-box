---
name: constructivist-poster
title: Constructivist poster
description: Diagonal compositions of red and black wedges, circles and bars on cream paper, heavy condensed capitals set on the diagonal and cut-out photographs: the constructivist poster look for announcements, titles and bold campaigns.
aliases: constructivism, constructivist, constructivist poster, russian constructivism, agitprop poster, propaganda poster style, soviet poster style, photomontage poster, diagonal poster, red and black poster, 构成主义, 构成主义海报, 苏联海报风格, soviet poster, russian avant-garde, propaganda poster, agitprop, diagonal
not: Black, white and one accent with grain and hard shadow light belong to Limited palette and noir; right-angle primary compositions belong to Bauhaus geometric.
---

# Constructivist poster

Everything leans: wedges, bars and words thrust along 30 to 45 degree diagonals across cream paper, in red and black only. Photographs are cut out and pasted in black. The picture shouts one message.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Agitprop poster.** One red wedge driving into a black circle, a two-word slogan on the diagonal, cream paper. Also called agitation poster, red wedge poster. Route: `svg.render` > `measure.grade`.
- **Photomontage cut-out.** Cut-out black photographs of people or machines at different scales on the diagonal, with red bars and type. Also called constructivist photomontage, cut out photo collage poster. Route: `video.segment` > `svg.render`.
- **Diagonal type stack.** Three words stacked and rotated 35 degrees, each a different size, red bar under the largest. Also called rotated type poster, slanted headline stack. Route: `web.snapshot` > `measure.text_match`.
- **Constructivist chart.** Bars as thick red and black wedges rising on a tilted axis, numerals huge; values still true to the data. Also called propaganda infographic, bold diagonal chart. Route: `web.snapshot` > `measure.chart_truth`.
- **Wedge title sequence.** Titles thrust in on diagonals and are wiped by red wedges every 2 to 3 seconds, march music. Also called constructivist titles, red wedge wipe titles. Route: `web.capture` > `measure.cuts`.

## What makes it read

1. Red #D52B1E covers 20% or more of the frame; black type and shapes; cream paper ground; nothing else (a dark red shade allowed).
2. The dominant edge direction is diagonal: at least 40% of strong edges at 25 to 50 degrees from horizontal.
3. Heavy condensed capitals, 2 to 4 words, stacked and rotated onto the diagonal; the largest word 15% or more of frame height.
4. Shapes: wedges, circles, thick bars and arrows; photographs as cut-out silhouettes in black or duotone red.
5. Print texture: paper grain 1 to 3 and a 1 to 2 px misregistration between red and black.
6. Motion thrusts along the diagonal and stops hard.

## Define the look first

- Typeface: heavy condensed sans capitals (Oswald or Anton from the library, both OFL), weight 700 to 900, rotated 30 to 45 degrees. League Spartan is in the image itself (`font-family: 'League Spartan'`, variable weight 100 to 900, OFL; Blender takes its file from `fc-list : family file | grep 'League Spartan'`): use it when the library is not at hand, and read the set headline back with `measure.layout`.
- Palette: cream paper #EFE3C8, black #121212, red #D52B1E with shade #8C1C13; red at least 20% of area.
- Layout: one main diagonal from a lower corner to the opposite upper corner; wedges and bars along it; a circle as counterweight; photos cut out.
- Motion: thrust along the diagonal over 200 to 300 ms with an ease-out and a hard stop, wedge wipes, rotations snapping in 15 degree steps.
- Camera: none, or a camera roll of 10 to 20 degrees held for the shot.
- Texture: paper grain 1 to 3 on `measure.grade`; red offset 1 to 2 px from black.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Black on cream at least 12:1; cream type reversed out of red.
- **Palette and saturation:** Three colours plus one red shade; saturation mean 20 to 45.
- **Texture and order:** Light paper grain and misregistration; never glossy.
- **Measure:** `measure.grade`: palette colours 6 or fewer, grain 1 to 3, palette distance to the swatch under 6, luma mean 40 to 75; diagonal edge share 40% or more (`sandbox.run`, numpy gradient angles).
- **Apply with:** `svg.render`, `web.capture`, `ffmpeg.run` (grain).

### Sound

- **Palette:** Industrial and choral: anvils, steam hits, snare rolls, brass fanfares, chanting choir pads.
- **Tempo and rhythm:** March at 100 to 120 bpm; each thrust on a downbeat.
- **Mix and effects:** Hits big and close, low end at 60 to 100 Hz; a short hall on brass. -14 LUFS.
- **Made with:** `sound.design`, `music.beats`, `mix.build`.

### Operations and skills used today

`svg.render`, `web.snapshot`, `web.capture`, `ffmpeg.run`, `video.segment` (cut-outs), `measure.grade`, `measure.layout`, `measure.text_match`, `sandbox.run` (Pillow, numpy); library fonts (`library_search` kind font); skills `render-box-pages`, `render-box-read-text`.

### Worked source

A first-test source for this style is in `examples/common/grid/constructivist-poster/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Constructivist poster",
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

- `src/draw.py`: the program in `examples/common/grid/constructivist-poster/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

24 fps, on ones. Shapes and words thrust in along the diagonal over 5 to 8 frames and stop dead; a wedge wipes the frame in 4 to 6 frames between messages; rotations snap in 15 degree steps. Hold each composed poster at least 1.5 seconds.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Set bold sans-serif type as part of the structure. | `svg.render`, `web.capture`, `measure.layout`, `image.palette_lock` | `measure.layout`: `measure.layout` finds the main axis angle within 15 to 45 degrees |
| `images` | Build from pure geometry, such as a red wedge against other shapes. | `image.cutout`, `sandbox.run` | `measure.visual`: each asset against its approved sheet within tolerance |
| `proof` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Limit inks to one or two plus paper, as costly colour printing forced. | `measure.grade`, `sandbox.run`, `svg.render`, `web.capture` | `measure.grade`: Signature: run `measure.grade` with `style: "constructivist-poster"` on each still; it checks red and its ... |

No stage of this pipeline takes: Tempo and rhythm: March at 100 to 120 bpm; each thrust on a downbeat. (`theme-tempo` in the studio pipeline); Palette: Industrial and choral: anvils, steam hits, snare rolls, brass fanfares, chanting ... (`score-sfx` in the studio pipeline); Mix and effects: Hits big and close, low end at 60 to 100 Hz; a short hall on brass. (`mix` in the studio pipeline).

## Loop

**Look brief.** Constructivist poster adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes constructivist poster look right"}`; `docs_list {q: "what goes wrong with constructivist poster"}`; `docs_list {q: "how do I check constructivist poster is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: diagonal words turned at most 40 degrees, solid ink on a solid band.
- Signature: run `measure.grade` with `style: "constructivist-poster"` on each still; it checks red and its shade on cream (`hues.count` at most 2); red over a fifth of the frame (`hues.chroma_share` at least 35); paper grain 1 to 3 (`texture.grain` 1 to 3.5). A take that fails it does not read as this style, however its colours look.
- `measure.grade`: red share 20% or more, grain 1 to 3, palette distance under 6.
- Diagonal edges: 40% or more of strong edges at 25 to 50 degrees (`sandbox.run`).
- `measure.layout`: the rotated words stay inside the frame (a turned text is measured by the upright box holding it); tesseract in `sandbox.run` reads their letters (`measure.text_match` scores a picture against a described subject and reads no letters).
- `measure.cuts` for wipe timing when the piece has several messages.

Common failures:
- Level composition: rotate the main axis to 30 to 45 degrees.
- Red under 20%: enlarge the wedge or field.
- Photographs in colour: threshold them to black or a red duotone.

## Not available yet

- An edge-orientation reading in `measure.grade` (today: numpy in `sandbox.run`).

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Constructivism_(art)
- https://en.wikipedia.org/wiki/Photomontage
- https://fonts.google.com/specimen/Oswald (SIL Open Font License)
- https://fonts.google.com/specimen/Anton (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Constructivist poster", "constructivism", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Signature: run `measure.grade` with `style: "constructivist-poster"` on each still; it checks red and its shade on cream (`hues.count` at most 2); red over a fifth of the frame (`hues.chroma_share` at least 35); paper grain 1 to 3 (`texture.grain` 1 to 3.5) · search: "constructivist", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Agitprop poster", "Photomontage cut-out"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/wedge.py`, `src/layers/montage.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build wedge** on its own branch (`src/layers/wedge.py`: diagonals, wedges and the red field; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render`, `video.segment` · world `world_branch`, `world_change` · check: `measure.grade`: red share 20% or more, grain 1 to 3, palette distance under 6 · search: "constructivist poster wedge"
6. **Build montage** on its own branch (`src/layers/montage.py`: the cut photo figures; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render`, `video.segment` · world `world_branch`, `world_change` · check: `measure.grade`: red share 20% or more, grain 1 to 3, palette distance under 6 · search: "constructivist poster montage"
7. **Build type** on its own branch (`src/layers/type.py`: the stacked slogan; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render`, `video.segment` · world `world_branch`, `world_change` · check: `measure.grade`: red share 20% or more, grain 1 to 3, palette distance under 6 · search: "constructivist poster type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout`, `measure.text_match`, `measure.grade` · world `world_change` · check: every item under Checks, legible text included · search: "Constructivist poster grade", "Constructivist poster sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`wedge` builds `src/layers/wedge.py`; `montage` builds `src/layers/montage.py`; `type` builds `src/layers/type.py` · merge order: wedge, then montage, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the angle of the main diagonal is trunk's `src/look.json`; a layer both moved is `escalate` to the trunk's layout. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Agitprop poster sub-look's values into `src/look.json`, take-b the Photomontage cut-out values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
