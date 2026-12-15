---
name: mid-century-modern
title: Mid-century modern
description: Warm mustard, teal, orange and olive shapes on cream, boomerangs and starbursts, angular thin-limbed figures, off-register colour and dry-brush texture, animated on twos: the 1950s and 1960s graphic and limited-animation look.
aliases: mid century modern, mid-century, midcentury, 1950s graphic design, 1960s illustration, atomic age, retro 50s, boomerang pattern, starburst pattern, jet age graphics, 中世纪现代风格, 五十年代复古, 原子时代
not: Clean saturated shapes at 30 fps with no texture belong to Flat vector; paper cut-outs on a table belong to Paper collage, clay and stop motion.
---

# Mid-century modern

Warm, slightly faded colours on cream, shapes that float off their outlines, starbursts and boomerangs, and figures drawn as a few angles. It moves sparingly, on twos, with held poses.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Limited-animation cartoon.** Angular thin-limbed figures on flat colour backgrounds, on twos and threes, long holds and panned backgrounds. Also called limited animation cartoon, 50s cartoon, angular cartoon. Route: `puppet.render` > `web.capture`.
- **Atomic-age ad.** A product floating among starbursts and boomerangs, script headline, offset-print colour. Also called 1950s advertisement, atomic age advert. Route: `svg.render` > `measure.grade`.
- **Mid-century travel poster.** A city or landscape in four flat colour bands with grain, sans caption at the base. Also called 60s travel poster, retro travel poster. Route: `svg.render` > `web.pdf`.
- **Cut-out title sequence.** Abstract bars and shapes slide and jump to a jazz track, names set in sans between them. Also called 50s title sequence, jazzy opening titles. Route: `web.capture` > `mix.build`.
- **Atomic textile pattern.** A repeating tile of boomerangs, starbursts and dots in four palette colours on cream. Also called boomerang pattern, starburst textile. Route: `svg.render` > `image.sheet`.

## What makes it read

1. Cream ground #F2E8D5; mustard, teal, burnt orange and olive each 5% or more; brown-black line.
2. Saturation moderate: mean 25 to 50 on `measure.grade` (warmer and duller than Flat vector).
3. Colour fills offset from their outlines by 3 to 6 px at 1080 (print misregistration), on at least half the shapes.
4. Dry-brush and paper texture: grain 2 to 4 on `measure.grade`.
5. Motifs: boomerangs, atomic starbursts, kidney shapes, thin angular figures with small heads.
6. Motion on twos at 12 drawings a second, held poses of 8 frames or more, backgrounds that pan.

## Define the look first

- Typeface: casual brush script for titles plus a rounded or geometric sans (Pacifico and Josefin Sans from the library, both OFL), set on a jaunty baseline (rotation 2 to 5 degrees).
- Palette: cream #F2E8D5, brown-black #2B211B, mustard #E0A526, teal #2A7F7A, burnt orange #D2601A, olive #7A8B3A.
- Layout: figures and objects as flat shapes with offset outlines; starbursts and boomerangs as fill motifs; one textured ground band.
- Motion: limited animation: 12 drawings a second on twos, holds of 8 to 24 frames, cycles of 8 to 12 drawings, panned backgrounds.
- Camera: pans and trucks on flat layers; no 3D camera.
- Texture: dry-brush edges and paper grain 2 to 4 on `measure.grade`.

## Build it

### In a page

Draw the frame as inline SVG in one page: ground, motifs, then type, each as named elements, with the palette as CSS variables holding exactly the hex values above. Drive every move from the capture's seek time (`window.__timelines`), not from wall time, so `web.capture` renders the same frame twice. Export the rest frames as SVG for `measure.layout`.

### As frames from Python

Pillow in `sandbox.run` draws the same layers from `src/look.json` (the values above) and `src/brief.json`, and writes `out/frame.png` with `out/frame.svg` (the layout the judge reads). Numpy covers patterns, grain and symmetry or edge readings. Encode sequences with `ffmpeg.run`.

### Grade and finish

- **Contrast:** Brown-black line on cream at least 10:1.
- **Palette and saturation:** Six colours; saturation mean 25 to 50; warm cast.
- **Texture and order:** Grain 2 to 4; edges softened by dry-brush; misregistration 3 to 6 px.
- **Measure:** `measure.grade`: palette colours 12 or fewer, saturation mean 25 to 50, grain 2 to 4, palette distance to the swatch under 6; held frames on twos (`measure.visual` per frame: every second frame unchanged).
- **Apply with:** `svg.render`, `sandbox.run` (Pillow grain), `web.capture`, `ffmpeg.run`.

### Sound

- **Palette:** Cool jazz and exotica: vibraphone, walking bass, bongos, flute; cartoon foley (pops, zips) for the limited-animation sub-look.
- **Tempo and rhythm:** Medium swing at 120 to 160 bpm; holds sit on rests.
- **Mix and effects:** Mono-ish narrow stereo, slight tape warmth, room reverb 0.6 to 1 s. -14 LUFS.
- **Made with:** `sound.design`, `music.beats`, `mix.build`.

### Operations and skills used today

`svg.render`, `web.capture`, `puppet.render`, `sandbox.run` (Pillow), `ffmpeg.run`, `measure.grade`, `measure.visual`, `measure.text_match`; library fonts (`library_search` kind font); skills `render-box-pages`.

### Worked source

A first-test source for this style is in `examples/common/grid/mid-century-modern/`: `draw.py` with `look.json` and `brief.json`. It was run (see First render).

### First render

The smallest source-only world that shows this look.

```json
{
  "goal": "A title card: one headline and one line under it, held, in this look.",
  "style": "Mid-century modern",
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

- `src/draw.py`: the program in `examples/common/grid/mid-century-modern/`, drawing the ground, the motifs and the words.
- `src/look.json`: this page's values (palette, ground, ink, accent, type).
- `src/brief.json`: the headline and the line under it.

**Pull.** `sandbox.run` writes `out/frame.png` and `out/frame.svg`.
**Judge first.** `measure.layout` on `out/frame.svg`; `measure.grade` on `out/frame.png` with the palette swatch as reference.
**Run.** The title card and a four-bar chart were drawn with this program and judged (14 Dec 2026): both pass `measure.layout`, `measure.chart_truth` for the chart and this page's `measure.grade` readings; the nearest style's take of the same briefs fails at least one of those readings.

## Motion

24 fps timeline, animated on twos (each drawing held 2 frames) and threes for slow moves; key poses held 8 to 24 frames; walk and idle cycles of 8 to 12 drawings; backgrounds pan at constant speed on ones under the characters.

## Production

This style follows the `print-editorial` production pipeline (lead skill `render-box-key-art-poster-and-cover-still`). The stages below change in this style; the rest run as that pipeline says: `brief`, `type`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `layout` | Reduce a subject to the fewest visual elements that keep its essence. | `sandbox.run`, `image.palette_lock`, `measure.grade`, `measure.layout` | `image.palette_lock`: `image.palette_lock` reports every pixel within the declared inks |
| `images` | Build with cut-paper pieces on a flat uniform ground. | `sandbox.run` | `measure.visual`: each asset against its approved sheet within tolerance |
| `proof` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `prepress` | Contrast: Brown-black line on cream at least 10:1. | `measure.grain`, `measure.visual`, `measure.grade`, `svg.render` | `measure.grain`: `measure.grain` finds grain present but below the declared level |

No stage of this pipeline takes: Tempo and rhythm: Medium swing at 120 to 160 bpm; holds sit on rests. (`theme-tempo` in the studio pipeline); Palette: Cool jazz and exotica: vibraphone, walking bass, bongos, flute; cartoon foley ... (`score-sfx` in the studio pipeline); Mix and effects: Mono-ish narrow stereo, slight tape warmth, room reverb 0.6 to 1 s. (`mix` in the studio pipeline).

## Loop

**Look brief.** Mid-century modern adds these lines to `src/look.md`, each with a value: typeface, palette, layout, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes mid-century modern look right"}`; `docs_list {q: "what goes wrong with mid-century modern"}`; `docs_list {q: "how do I check mid-century modern is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): the checks below; `measure.grade` with a swatch of the palette as reference gives the palette distance.
**Ladder.** 1 the layout with the look's fixed choices and no ornament, check: `measure.layout` · 2 the full palette and motifs, check: `measure.grade` readings · 3 motion at the look's cadence, check: the motion rule under Motion · 4 texture and finish, check: every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "mid-century-modern"` on each still; it checks dry-brush edges and paper grain 2 to 4 (`texture.grain` 1.8 to 3.6); no clean vector fills (`tone.flat_share` at most 20). A take that fails it does not read as this style, however its colours look.
- `measure.grade`: saturation mean 25 to 50, grain 2 to 4, palette distance under 6.
- `measure.visual` per frame: character layers change only every second frame (on twos).
- Offset fills: in the SVG, fill shapes are translated 3 to 6 px from their outline paths.
- tesseract in `sandbox.run` reads the script title (`measure.text_match` scores a picture against a described subject and reads no letters).

Common failures:
- Clean digital look: add 2 to 4 grain and offset the fills.
- Smooth tweened motion: hold drawings on twos.
- Over-saturated colours: use the faded palette.

## Not available yet

- A misregistration reading (today: compare fill and outline positions in the SVG).

## Sources

Read for the movement's measurable traits; no named artist's or studio's work is copied. Fonts named here are open (SIL Open Font License); search the library first.

- https://en.wikipedia.org/wiki/Mid-century_modern
- https://en.wikipedia.org/wiki/Limited_animation
- https://en.wikipedia.org/wiki/Googie_architecture
- https://fonts.google.com/specimen/Pacifico (SIL Open Font License)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/draw.py`, `src/look.json`, `src/brief.json`) once · search: "Mid-century modern", "mid century modern", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, motion, camera, texture to `src/look.json`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Signature: run `measure.grade` with `style: "mid-century-modern"` on each still; it checks dry-brush edges and paper grain 2 to 4 (`texture.grain` 1.8 to 3.6); no clean vector fills (`tone.flat_share` at most 20) · search: "mid-century", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Mid-century travel poster", "Cut-out title sequence"
4. **Lay out the assembly** (a stub that renders nothing at `src/layers/ground.py`, `src/layers/motif.py`, `src/layers/type.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build ground** on its own branch (`src/layers/ground.py`: the flat colour ground; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade`: saturation mean 25 to 50, grain 2 to 4, palette distance under 6 · search: "mid-century modern ground"
6. **Build motif** on its own branch (`src/layers/motif.py`: atomic shapes and figures; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade`: saturation mean 25 to 50, grain 2 to 4, palette distance under 6 · search: "mid-century modern motif"
7. **Build type** on its own branch (`src/layers/type.py`: the type; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: `measure.grade`: saturation mean 25 to 50, grain 2 to 4, palette distance under 6 · search: "mid-century modern type"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.grade`, `measure.text_match` · world `world_change` · check: every item under Checks, legible text included · search: "Mid-century modern grade", "Mid-century modern sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`ground` builds `src/layers/ground.py`; `motif` builds `src/layers/motif.py`; `type` builds `src/layers/type.py` · merge order: ground, then motif, then type; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: palette is trunk's `src/look.json`; a clash in `src/draw.py` is `take_both` in layer order. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Mid-century travel poster sub-look's values into `src/look.json`, take-b the Cut-out title sequence values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
