---
name: plotter-and-geometric-line-art
title: Plotter and geometric line art
description: Compositions made only of lines, as if drawn by a pen plotter: families of curves, hatching, packed shapes and paths, in one to three inks on a plain ground.
aliases: pen plotter, plotter art, line art generative, axidraw style, geometric line art, spirograph, string art, one line drawing, hidden line render, contour lines, topographic lines, 绘图仪艺术, 几何线条
not: Filled or shaded computed pictures belong to Shader and generative; hand hatching for tone belongs to Pen-and-ink and engraving.
---

# Plotter and geometric line art

Compositions made only of lines, as if drawn by a pen plotter: families of curves, hatching, packed shapes and paths, in one to three inks on a plain ground. The output is vector, prints well and loops cleanly.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Flow-field line plots.** Evenly spaced streamlines of one width with a minimum distance between lines. Also called plotter flow field, hair-like lines. Differs by: Streamlines with a minimum separation of 4 to 8 px; One stroke width, no fill; Lines stop at the separation distance or the frame edge; 500 to 3,000 lines; Tidy and sort before drawing. Route: `sandbox.run` > `svg.render`. Tell it apart by: SVG has no fills and one stroke width; No two lines closer than the separation; Against Flow fields (Shader): discrete opaque lines.
- **Geometric construction.** Circles, polygons and tangents built step by step with guides at 30% opacity. Also called sacred geometry, math line animation. Differs by: Guides at 30% opacity, results at 100%; Each step: `Create` over 0.8 to 1.2 s, then a hold; Compass arcs and straightedge lines only; One accent colour for the result; Labels optional. Route: `manim.render` or `web.capture`. Tell it apart by: Elements appear in order (ink rises in steps); Final figure symmetric within 2 px; Against String art: shows the steps and guides.
- **Hidden-line 3D.** 3D forms as visible edges only, hidden lines removed, optional dashed hidden edges. Also called wireframe plot, technical line drawing, blueprint. Differs by: Freestyle: `scene.render.use_freestyle`, `line_thickness` 1 to 2 px, silhouette, border and crease selected; Surfaces white or transparent; no shading; Orthographic or long lens; Or Line Art modifier on a Grease Pencil object; Output is pixels, not SVG. Route: `blender.render` (Freestyle, Cycles) or `sandbox.run`; Freestyle works with Cycles today and with EEVEE when offered (GPU machines, being built); Line Art is engine-independent. Tell it apart by: Two colours; No hidden edges visible; Against Map lines: a modelled object.
- **Map and terrain lines.** Roads or elevation as lines only, width by class, no labels. Also called street map art, ridge line plot, contour map. Differs by: Roads from an OSM extract the caller supplies; width by class (3, 2, 1 px); Or ridge lines: 60 to 100 horizontal profiles of a height field with hidden parts removed; No labels; one ink; Margins 8%; Draw on by class or front to back. Route: `sandbox.run` (GeoJSON or height field) > `svg.render`. Tell it apart by: No fills; Bounds match the extract; Against Hidden-line 3D: data is geographic.
- **One-line drawing.** One unbroken path draws a figure; constant width, round joins, drawn on at constant speed. Also called continuous line art, single line portrait. Differs by: One path; no pen lifts; Constant width 2 to 4 px, round joins; Draw on at constant speed over 3 to 6 s; Simplify to remove jitter; From a picture: trace, then join paths end to end. Route: `svg.trace` or `sandbox.run` > `web.capture` (draw-on). Tell it apart by: Path count equals 1; Ink coverage rises steadily; Against Hatched plots: a single contour, no tone.
- **String art and spirographs.** Straight chords between points on a circle, or summed rotating circles; hundreds of lines at 30 to 50% opacity. Also called string art, spirograph, harmonograph. Differs by: Points on a circle (120 to 360); chords from i to k times i mod n; Or sums of two or three rotating circles; Lines at 30 to 50% opacity, width 1 px; Draw on one chord at a time, or all by parameter sweep; One or two colours. Route: `sandbox.run` > `svg.render`. Tell it apart by: All line ends lie on the circle; Line count equals the point count; Against Geometric construction: no guides; the envelope is the picture.

## What makes it read

1. Lines only: no fills, gradients or blur. (The Bauhaus sub-look is the one exception: flat fills, no gradients.)
2. One or two line widths for the whole piece (0.3 to 0.7 mm on A3, which is 1.5 to 3 px at 1080p).
3. One to three ink colours on an off-white or dark ground.
4. Lines do not cross untidily: either they never touch (minimum spacing) or crossings are the point.
5. A clear margin of 5 to 10% on all sides.
6. Tone comes from line density, not from opacity.
7. The same seed and settings always give the same drawing; both are saved with the SVG.
8. In motion, lines draw on at constant pen speed, or one parameter sweeps in a loop.

## Define the look first

- System: one sub-look. Default a flow-field trace with minimum spacing.
- Paper: default A3 portrait ratio for stills, 16:9 or 1:1 for video.
- Ink: default one dark ink (#1A1A1A) on #F3EFE4.
- Line width: default 2 px at 1080p, round caps.
- Density: default 800 to 2,000 lines.
- Seed and settings: written to `settings.json` beside the SVG.
- Motion: draw-on in pen order, or a parameter sweep. Default draw-on over 6 seconds then a 2 second hold.

## Build it

### Cycles route

Hidden-line drawings of 3D scenes: Freestyle on (`scene.render.use_freestyle`), line thickness 1.5 to 2 px (`scene.render.line_thickness`, or `thickness` on the line style), edge types Silhouette, Border and Crease (`select_silhouette`, `select_border`, `select_crease` on the line set). Or Grease Pencil with the Line Art modifier (`GreasePencilLineartModifier`, `source_collection`). Freestyle renders with Cycles today and also with EEVEE once it is offered; Line Art is engine-independent. Orthographic or long-lens camera. SVG export of these lines is an add-on and is not confirmed on the image.

### As SVG from Python

1. Generate polylines with numpy. Flow field: sample angle = noise(x * 0.002, y * 0.002) * 2 pi; trace each line by 2 px steps until it leaves the margin or comes within the minimum spacing (6 to 12 px) of an existing line, using a grid of occupied cells.
2. Tile paths: for each cell choose one of two arc tiles with probability about 0.6, then join segments end to end into long paths.
3. Circle packing: propose random centres, grow each radius until it touches a neighbour or the margin, keep 500 to 3,000.
4. Hatching from an image: for each scanline spaced 4 to 10 px, draw only where luminance is below a threshold; repeat at a second angle with a lower threshold.
5. Write an SVG with one `<path>` per polyline, `fill="none"`, `stroke-linecap="round"`, and group paths by ink colour as layers.
6. Rasterise with `svg.render` (`width` 1920 or `zoom`), or with `resvg` inside the same `sandbox.run`.
7. Tidy for a real plotter (optional): merge paths whose ends meet, sort to reduce pen travel, simplify to 0.1 mm.

### In a page

Draw the same polylines on a canvas or as SVG. Draw-on: compute each path's length, lay all paths end to end on one time line at constant speed (600 to 1,200 px a second, or the total length divided by the draw time), and at time t show paths fully drawn before t and the current one up to its partial length with `stroke-dasharray`. Add a small dot at the pen position. p5.js is carried in `vendor/`.

### In Manim

`Create` on a `VMobject` draws a path on; `ParametricFunction` gives curve families. Good for mathematical curves.

### On footage

`svg.trace` (vtracer, binary mode) turns a high-contrast frame into outlines; hatching from frames works as in step 4. Frame-to-frame flicker is strong: use it for stills or stylised 8 fps passages.

### Grade and finish

- **View transform:** None.
- **Contrast:** Line on ground: one or two values. Dark ground with light lines glows; light ground with dark lines reads as paper.
- **Palette and saturation:** One to three pen colours. Overlaps of translucent lines build density.
- **Texture and order:** Pen realism if wanted: slight line-width wobble, ink pooling at line ends, paper tooth 4 %. For screen pieces a faint glow (blur and screen 10 %). Keep lines at least 1.5 px wide at delivery.
- **Measure:** Line width after encode; only pen colours present; no moiré at delivery size (render at 2× and downscale).
- **Apply with:** `svg.render`, `web.capture`, `sandbox.run`, `media.transcode` at high bitrate.

### Sound

- **Palette:** The machine drawing: stepper-motor whine whose pitch follows the pen's speed, a pen-down click, paper hum. Or pure tones mapped from the geometry: a sine per line, pitch from height, pan from horizontal position. Music: minimal, mathematical, sine and bell tones, a slow sequence.
- **Tempo and rhythm:** No fixed tempo; the drawing speed sets the rhythm. With music, 60 to 100 bpm in strict repeating patterns.
- **Mix and effects:** Clean and narrow. Motor tones at 200 to 1,200 Hz with a little saw harmonics; sines kept under -12 dBFS each so many can sum. Short room or none. -18 to -16 LUFS.
- **Made with:** `sound.patch` (oscillators driven by path speed exported from the drawing code), `sandbox.run` to turn path data into control values, `mix.build`.

### Operations and skills used today

`sandbox.run` (numpy, Pillow, resvg), `svg.render`, `svg.trace`, `web.capture`, `manim.render`, `blender.render`, `measure.layout`; vendored p5.js and D3.

### Worked source

A first-test source for this style is in `examples/common/grid/plotter-and-geometric-line-art/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One page of seeded concentric line work as an SVG, with a report.",
  "style": "Plotter and geometric line art",
  "checks": [
    "the SVG has strokes only, one width",
    "nothing crosses the page margin",
    "the same seed gives the same hash"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "python",
    "entry": "src/plot.py",
    "outputs": "declared",
    "paths": [
      "out/plot.svg",
      "out/report.json"
    ]
  },
  "sources": [
    "src/look.md",
    "src/plot.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/plot.py`: generates polylines from a fixed seed (offset rings with a small noise), writes them as an SVG of one stroke width and no fills on an A4 page with a margin, and reports path count, total length and a hash.

**Pull.** `sandbox.run` with the recipe's parameters writes `out/plot.svg`, `out/report.json`.
**Judge first.** read `out/report.json`; rasterise with `svg.render` and look at the page.
**Worked source.** `examples/common/grid/plotter-and-geometric-line-art/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

24 or 30 fps, on ones. Draw-on at constant pen speed with no easing on the pen, easing only on camera. A pen-up jump is a cut, not a drawn line. Parameter sweeps complete a whole cycle in the loop. Hold the finished drawing at least 2 seconds.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Set paper size, margins and pen widths in millimetres first. | `sandbox.run`, `measure.layout` | `measure.layout`: `measure.layout` finds all strokes inside the margins |
| `animation` | Motion: draw-on in pen order, or a parameter sweep. Default draw-on over 6 seconds then a 2 second hold. | `line.flow`, `image.streamlines`, `svg.render`, `svg.trace` | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `sound` | Tempo and rhythm: No fixed tempo; the drawing speed sets the rhythm. With music, 60 to 100 bpm in strict repeating patterns. | `sound.patch`, `sandbox.run`, `mix.build` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | Merge connected lines, sort paths to cut pen-up travel and remove duplicates. | `svg.render`, `web.capture`, `sandbox.run`, `media.transcode` | `measure.grade`: Line width after encode; only pen colours present; no moiré at delivery size (render at 2× and downscale). |

## Loop

**Look brief.** Plotter and geometric line art adds these lines to `src/look.md`, each with a value: system, paper, ink, line width, density, seed and settings, motion. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes plotter and geometric line art look right"}`; `docs_list {q: "what goes wrong with plotter and geometric line art"}`; `docs_list {q: "how do I check plotter and geometric line art is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): The SVG has no element with a fill other than `none` (except in the Bauhaus sub-look) and at most three stroke colours and two stroke widths; Margin: the bounding box of all paths sits inside the margin; Minimum spacing: sample points along lines and test the nearest other line; under 2% of samples may be closer than the minimum. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: the SVG has no element with a fill other than `none` (except in the Bauhaus sub-look) and at most three stroke colours and two stroke widths · 2 the full palette, line and light on that still, check: margin: the bounding box of all paths sits inside the margin · 3 motion at the look's own cadence (lookup), check: minimum spacing: sample points along lines and test the nearest other line; under 2% of samples may be closer than the minimum · 4 texture, grade and finish (lookup), check: ink coverage of the raster: between 8 and 35% of pixels inked; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: letters stroked at least 3 px at 1080, and the line field stops a letter height from them.
- The SVG has no element with a fill other than `none` (except in the Bauhaus sub-look) and at most three stroke colours and two stroke widths.
- Margin: the bounding box of all paths sits inside the margin.
- Minimum spacing: sample points along lines and test the nearest other line; under 2% of samples may be closer than the minimum.
- Ink coverage of the raster: between 8 and 35% of pixels inked.
- Draw-on: total visible length grows linearly with time (sample five frames).

Common failures:
- Hairy clumps where lines converge: enforce minimum spacing and stop lines early.
- Paths revealing in file order instead of pen order: sort paths by nearest end point first.
- Thin lines vanishing in video compression: at least 2 px wide at delivery size, and avoid pure 1 px diagonals.

## Not available yet

vpype (MIT, on PyPI), the usual finishing pipeline for line drawings (crop, scale, page layout, merge near line ends, simplify, sort, write), is not in the worker image; its command flags have not been read against a pinned version.

- vpype: merge, sort, simplify, crop and lay out line work; writes plotter-ready SVG.
- vsketch: a Processing-like Python API that outputs clean vector lines with seeds and parameter sweeps.
- svgpathtools: path lengths, points along paths, offsets.
- OSMnx: street networks for map posters (needs data fetched ahead; the worker has no internet).
- perfect-freehand and svg2roughjs: pressure-like or rough hand strokes for a pen-drawn variant.
- thi.ng/umbrella: geometry and packing helpers in pages.
- For the Flow-field line plots sub-look: vsketch, vpype.
- For the Geometric construction sub-look: manim-voiceover.
- For the Hidden-line 3D sub-look: vpype.
- For the Map and terrain lines sub-look: OSMnx, vpype.
- For the One-line drawing sub-look: svgpathtools, Vivus.
- For the String art and spirographs sub-look: svgpathtools.
- For the grade: lutgen-rs.

Not verified for this page:

- Nothing was rendered. Freestyle and Line Art property names were confirmed in Blender's source but not rendered; SVG export from Blender is unconfirmed. Plotter optimisation matters only if someone plots the file.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From abey79/vpype, README (MIT).**
- **What it teaches**:
  - A line drawing is finished by a pipeline of commands, not by the generator: read the SVG, then crop, scale to a size, lay out on a page (`--page-size a4`, centred), merge line ends that nearly touch, simplify, sort paths, and write.
  - Units are real (cm, mm, in); layers map to pens, each with colour, pen width and name.
  - A seed option fixes generative plug-ins (`-s 37`), so a plot is reproducible.
  - The page size and centring belong to the write step, so one drawing can be laid out for several formats.
- **Agent loop**: write source (the generator makes raw lines), then a deterministic clean-up before render, then judge.
- **Does not transfer**: The interactive viewer. vpype (PyPI 1.15.0, MIT, 0.5 MB) is not in the worker image: see Not available yet. Until it is, do the merge, simplify and sort steps in your own code in `sandbox.run` and send the SVG to `svg.render`.

## Sources

- https://www.tylerxhobbs.com/words/flow-fields , https://github.com/abey79/vpype , https://github.com/abey79/vsketch , https://anvaka.github.io/city-roads/
- https://www.reddit.com/r/generative/top/?t=year , https://www.reddit.com/comments/1wa0234
- Flow-field line plots: https://www.tylerxhobbs.com/words/flow-fields
- Flow-field line plots: https://www.youtube.com/watch?v=na7LuZsW2UM
- Geometric construction: https://docs.manim.community/en/stable/reference/manim.mobject.graphing.functions.ParametricFunction.html
- Geometric construction: https://docs.manim.community/en/stable/reference/manim.animation.creation.Create.html
- Hidden-line 3D: https://github.com/abey79/vpype
- Hidden-line 3D: https://www.youtube.com/watch?v=-urA3hqzF30
- Map and terrain lines: https://www.youtube.com/watch?v=qyNWDzO6kKQ
- Map and terrain lines: https://github.com/gboeing/osmnx
- One-line drawing: https://github.com/mathandy/svgpathtools
- One-line drawing: https://www.youtube.com/watch?v=H-NArgTCTyc
- String art and spirographs: https://www.youtube.com/watch?v=WGccIFf6MF8
- String art and spirographs: https://www.youtube.com/watch?v=y-5VmBZbbZ8
- Sound: https://en.wikipedia.org/wiki/Sonification
- **Practice restated from** https://github.com/abey79/vpype (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/plot.py`) once · search: "Plotter and geometric line art", "pen plotter", "world.render.json"
2. **Fix the look** (write system, paper, ink, line width, density, seed and settings, motion to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: The SVG has no element with a fill other than `none` (except in the Bauhaus sub-look) and at most three stroke colours and two stroke widths · search: "plotter art", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Flow-field line plots", "Geometric construction"
4. **Lay out the assembly** (split `src/plot.py` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build field** on its own branch (its block of `src/plot.py`: the field or construction block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Margin: the bounding box of all paths sits inside the margin · search: "plotter field"
6. **Build paths** on its own branch (its block of `src/plot.py`: the path tracing block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Margin: the bounding box of all paths sits inside the margin · search: "plotter paths"
7. **Build optimise** on its own branch (its block of `src/plot.py`: the merge and pen-order block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `svg.render` · world `world_branch`, `world_change` · check: Margin: the bounding box of all paths sits inside the margin · search: "plotter optimise"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout` · world `world_change` · check: every item under Checks, legible text included · search: "Plotter and geometric line art grade", "Plotter and geometric line art sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`field` builds its block of `src/plot.py`; `paths` builds its block of `src/plot.py`; `optimise` builds its block of `src/plot.py` · merge order: field, then paths, then optimise; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each block sits between comment fences with a blank line around it; a clash is `take_ours` or `take_theirs` by the report's path count. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Flow-field line plots sub-look's values into `src/look.md`, take-b the Geometric construction values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
