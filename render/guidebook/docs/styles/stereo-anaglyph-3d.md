---
name: stereo-anaglyph-3d
title: Stereo anaglyph 3D
description: Red-cyan anaglyph stereo: the left eye's picture in the red channel, the right eye's in green and blue, so near things split into red and cyan fringes 6 to 24 px apart while things at the screen plane stay grey.
aliases: anaglyph, anaglyph 3d, red cyan 3d, red and blue 3d glasses, 3d glasses look, stereoscopic, stereo 3d, stereo pair, retro 3d movie, dubois anaglyph, 红蓝3D, 立体视觉, 红青立体, red and blue glasses, red-blue, 3d glasses, pops out of the screen
not: A fixed RGB split with scanlines as a glitch is Glitch, CRT and Y2K screen; this split varies with depth and is meant to be viewed through glasses.
---

# Stereo anaglyph 3D

Two cameras a few centimetres apart; one picture goes to the red channel, the other to green and blue. Through red-cyan glasses each eye sees its own picture and the brain fuses depth. Without glasses the frame is mostly grey with red and cyan fringes whose width grows with distance from the screen plane.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Grey anaglyph.** Both eyes as luma; no colour except the fringes; the least ghosting. Also called monochrome anaglyph, grey red cyan. Route: two renders > sandbox.run (left luma to red, right luma to green and blue) > measure.grade.
- **Dubois colour anaglyph.** Dubois least-squares matrices keep some colour; reds go dark, saturation mean 15 to 35. Also called optimised anaglyph, half colour anaglyph. Route: two renders > sandbox.run (Dubois matrices) > measure.grade.
- **Pop-out title.** The title at negative parallax (in front of the screen) 18 to 24 px, background at 0; a 1950s B-movie feel. Also called 3d pop out text, comic 3d title. Route: svg.render (two offsets) > sandbox.run > measure.grade.
- **Side-by-side stereo pair.** Two views side by side, each half width, for a viewer or headset; no colour coding. Also called stereo card, cross eye stereo. Route: blender.render (stereoscopy views) > sandbox.run (pack) > media.verify.
- **Wiggle stereo.** Left and right views alternating every 2 to 4 frames, the screen-plane subject pinned still; no glasses needed. Also called wigglegram, stereo wiggle gif. Route: two renders > video.gif > measure.grade.

## What makes it read

1. Mostly grey: saturation mean 1 to 35.
2. Red and cyan fringes cover 1 to 20 % of the frame (pixels whose red and green differ by more than 15 %).
3. The red and cyan edges align at a horizontal shift of 6 to 24 px at 480 p (disparity read by matching the channels' edges).
4. No vertical offset between the eyes.
5. The subject of attention sits near the screen plane; only a few things come forward.
6. No scanlines or raster faults: `texture.edges` 0 to 6.

## Define the look first

- Eyes: interaxial 1/30 of the distance to the nearest object; converge on the subject.
- Disparity budget: -24 to +12 px at 480 p width (about 5 % of the width in front, 2.5 % behind).
- Palette: grey for the grey anaglyph; Dubois matrices for colour.
- Luma contrast: subject and ground differ by 0.25 luma or more in the render itself, because colour contrast is lost and a curve afterwards cannot split equal lumas.
- Type: bold sans, placed in front of the screen.
- Motion: slow, things moving toward the viewer; no fast pans (they break fusion).
- Texture: clean.
- Write these values in `src/look.json` in the world; the worked take reads exactly that file.

## Build it

### Cycles route

1. Output properties, Stereoscopy, Views Format Stereo 3D, mode Anaglyph, or render the two views and combine in `sandbox.run`; camera Stereoscopy convergence at the subject, interocular 0.065 m scaled to the scene. Unrun on this Mac: farm case `blender.render` smoke case with stereoscopy on.

### Two pictures to one anaglyph

1. In `sandbox.run`: left luma to red, right luma to green and blue (grey), or the Dubois 3x3 matrices for colour.
2. For 2D layers, offset each layer horizontally by its parallax (near +, far -), as the worked take does.

### Grade and finish

- **View transform:** Standard.
- **Contrast:** Raise luma contrast between subject and ground to 0.25 or more before combining.
- **Palette and saturation:** Saturation mean 1 to 35.
- **Texture and order:** Eyes, grade each the same, combine last.
- **Measure:** `measure.grade` saturation and edges; fringe share and disparity by script in `sandbox.run`.
- **Apply with:** `blender.render`, `svg.render`, `sandbox.run`, `measure.grade`.

### Sound

- **Palette:** Theremin, strings stabs, a 1950s B-movie score; or modern sound effects swooping front to back.
- **Tempo and rhythm:** Free.
- **Mix and effects:** Movement panned with objects coming forward; -16 LUFS.
- **Made with:** `music.midi` + `music.render`, `sound.spatial`, `mix.build`.

### Operations and skills used today

`blender.render`, `svg.render`, `sandbox.run`, `video.gif`, `measure.grade`, `video.frames`, `media.verify`.

### Worked source

`examples/common/grid/stereo-anaglyph-3d/` holds this style's `look.json` and a README; the drawing program both takes ran is `examples/common/grid/screen-and-photo-takes/take.py`, with its scripted readings in `readings.py` there.

### First render

The smallest source-only world that shows this look. It ran through `sandbox.run` on 14 Dec 2026 (see Two takes through the judge).

```json
{
  "goal": "A product still in the Stereo anaglyph 3D look, judged against this page's values.",
  "style": "Stereo anaglyph 3D",
  "checks": [
    "Mostly grey: saturation mean 1 to 35",
    "Red and cyan fringes cover 1 to 20 % of the frame (pixels whose red and green differ by more than 15 %)",
    "The red and cyan edges align at a horizontal shift of 6 to 24 px at 480 p (disparity read by matching the channels' edges)"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/take.py",
    "outputs": "declared",
    "paths": [
      "out/still.png"
    ]
  },
  "sources": [
    "src/look.json",
    "src/brief.json",
    "src/take.py"
  ]
}
```

- `src/look.json`: this page's values (copy of the worked source's).
- `src/brief.json`: `{"kind": "packshot", "words": "NOVA", "sub": "cold brew, 250 ml"}`; `kind: sting` writes 24 frames instead.
- `src/take.py`: the shared drawing program.

**Pull.** `sandbox.run` writes `out/still.png` (or `out/f00.png` to `out/f23.png`).
**Judge first.** `measure.grade` on the still (or the middle frame), then the scripted readings for what the grade does not read.

## Motion

Slow and frontal: objects come toward the viewer, the camera dollies forward. 24 fps, continuous; no fast lateral pans.

## Production

This style follows the `animated-3d-film` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `bible`, `storyboard`, `animatic`, `lighting`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Eyes: interaxial 1/30 of the distance to the nearest object; converge on the subject. | `sandbox.run`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `assets` | closed meshes, applied scale and no missing textures | as the base stage | `blender.check`: closed meshes, applied scale and no missing textures |
| `layout` | Understand parallax: behind the screen plane is positive, in front is negative. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `animation` | Motion: slow, things moving toward the viewer; no fast pans (they break fusion). | as the base stage | `measure.motion`: the exported camera or pose curve file (render.motion.v1) passes its jerk and limit blockers |
| `compositing` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run`, `ffmpeg.run`, `video.depth` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Objects in front of the screen cut by the frame edge. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `sound` | Tempo and rhythm: Free. | `music.midi`, `music.render`, `sound.spatial`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Pick an anaglyph matrix: true, grey, colour, half colour or optimised. | `media.transcode`, `measure.visual`, `media.verify`, `measure.grade` | `measure.visual`: vertical disparity between eyes is zero (`measure.visual` of rows) |

## Loop

**Look brief.** Stereo anaglyph 3D adds these lines to `src/look.md`, each with a value: frame, palette, light, lens, type, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes stereo anaglyph 3d look right"}`; `docs_list {q: "what goes wrong with stereo anaglyph 3d"}`; `docs_list {q: "how do I check stereo anaglyph 3d is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): `measure.grade` on each, checked against What makes it read; motion by the share of repeated frames.
**Ladder.** 1 one still with the frame and palette only, check: the grade's palette and luma values · 2 the full light and type on that still, check: every value of What makes it read that a still shows · 3 motion at the look's own cadence, check: held-frame share · 4 texture and finish, check: grain and edges, and every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: words on the zero-parallax plane, or set after the channel split, so red and cyan copies coincide.
- Saturation mean 1 to 35 (take: 2.5); fringe share 1 to 20 % (3.2); disparity 6 to 24 px (8); edges 0 to 6 (2.1).
- Fringe share under 1 %: widen the disparity within 6 to 24 px or frame the subject larger so its edges run longer; a contrast curve after the split makes no fringe.
- The glitch neighbour fails disparity (a fixed 3 px split) and edges (scanlines).
- Common failures: (1) a grey anaglyph of a colourful scene loses its subject: the first take read no fringes at all because the orange product and grey ground had the same luma; raise luma contrast in the render (a darker or lighter ground, measured as subject and ground luma 0.25 apart), because a contrast curve after the render cannot separate two equal lumas (an exploded-view take under four curve steps still read fringe 0.7 % and saturation 0.4); (2) disparity beyond 5 % of the width cannot be fused; (3) a vertical offset between eyes causes strain: keep it 0.
- `measure.grade` reads luma, clipping, saturation and balance; its palette and texture readings (`palette.colours`, `texture.edges`, `texture.grain`) come with the round 19 judge change. Held frames, fringe share and disparity are scripted in `sandbox.run`.

## Two takes through the judge

Run on 14 Dec 2026 through the real `sandbox.run` (Python with numpy and Pillow), 480x270, judged with `measure.grade`'s numbers. Take 1 is a Product ad packshot still; take 2 a Title and logo sting of 24 frames at 24 fps, judged on its middle frame and its frame differences. The nearest neighbour, Glitch, CRT and Y2K screen, was drawn by the same program from its own page's defaults (3 px RGB split, scanlines every second row, blacks lifted 6 %, green cast 3 %).

| Take | Passes | Readings | Neighbour fails | Palette distance to the neighbour |
| --- | --- | --- | --- | --- |
| Product ad packshot | yes | sat_mean 2.51, fringe 3.15, disparity 8, edges 2.12 | disparity, edges | 18.4 |
| Title and logo sting | yes | sat_mean 2.51, fringe 3.15, disparity 8, edges 1.98 | disparity, edges | 18.41 |

Palette distance is the share-weighted RGB distance from this take's top colours to the neighbour's, in per cent of the colour cube's diagonal (0 is the same colours).

## Not available yet

- A disparity and fringe reading as an operation (script today).
- A stereo pair option on the render operations.

Not verified for this page:

- The take was judged by numbers only, not viewed through glasses.
- Sound is written from general practice; nothing here was mixed or measured.

## Sources

- https://en.wikipedia.org/wiki/Anaglyph_3D
- https://en.wikipedia.org/wiki/Stereoscopy
- https://en.wikipedia.org/wiki/Wiggle_stereoscopy
- https://docs.blender.org/manual/en/latest/render/output/properties/stereoscopy/index.html

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.json`, `src/brief.json`, `src/take.py`) once · search: "Stereo anaglyph 3D", "anaglyph", "world.render.json"
2. **Fix the look** (write eyes, disparity budget, palette, luma contrast, type, motion, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Saturation mean 1 to 35 (take: 2.5); fringe share 1 to 20 % (3.2); disparity 6 to 24 px (8); edges 0 to 6 (2.1) · search: "anaglyph 3d", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Dubois colour anaglyph", "Grey anaglyph"
4. **Lay out the assembly** (a stub that renders nothing at `src/stages/pair.py`, `src/stages/depth.py`, `src/stages/combine.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build pair** on its own branch (`src/stages/pair.py`: the left and right views; rendered alone with the trunk's op and params) · ops `sandbox.run` · world `world_branch`, `world_change` · check: Fringe share under 1 %: widen the disparity within 6 to 24 px or frame the subject larger so its edges run longer; a contrast curve after the split makes no fringe · search: "stereo anaglyph 3d pair"
6. **Build depth** on its own branch (`src/stages/depth.py`: the parallax budget and window; rendered alone with the trunk's op and params) · ops `sandbox.run` · world `world_branch`, `world_change` · check: Fringe share under 1 %: widen the disparity within 6 to 24 px or frame the subject larger so its edges run longer; a contrast curve after the split makes no fringe · search: "stereo anaglyph 3d depth"
7. **Build combine** on its own branch (`src/stages/combine.py`: the anaglyph matrix; rendered alone with the trunk's op and params) · ops `sandbox.run` · world `world_branch`, `world_change` · check: Fringe share under 1 %: widen the disparity within 6 to 24 px or frame the subject larger so its edges run longer; a contrast curve after the split makes no fringe · search: "stereo anaglyph 3d combine"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.grade`, `media.verify` · world `world_change` · check: every item under Checks, legible text included · search: "Stereo anaglyph 3D grade", "Stereo anaglyph 3D sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`pair` builds `src/stages/pair.py`; `depth` builds `src/stages/depth.py`; `combine` builds `src/stages/combine.py` · merge order: pair, then depth, then combine; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: eye separation is trunk's `src/look.json`; a clash in `src/take.py` is `take_both` in stage order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Dubois colour anaglyph sub-look's values into `src/look.json`, take-b the Grey anaglyph values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
