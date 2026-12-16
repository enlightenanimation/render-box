---
name: render-box-infographic-and-diagram
description: Make a finished still that explains with structure - a chart, a flow diagram, a labelled cutaway, a timeline, a comparison or a full infographic - as SVG, PNG and PDF from code, with every label measured for size, contrast and overlap, and an optional build-on animation. Use it for "an infographic of these numbers", "a flowchart of this process", "a labelled diagram of how it works", "a timeline graphic", "turn this table into a chart for print". Not for a narrated data film (render-box-data-and-documentary-story), an explainer video (render-box-explainer) or a slide deck (render-box-slide-deck-and-presentation).
---

# Infographic and diagram

Use it when the deliverable is one still (or a short set) that a reader studies. A narrated film built on data goes to `render-box-data-and-documentary-story`; a video that explains to `render-box-explainer`; many pages presented in order to `render-box-slide-deck-and-presentation`.

## What done looks like

- The figure as SVG (text kept as text), as PNG at the stated size, and as PDF at the stated page size.
- Every number and label matches the supplied data or text exactly; the source of the data is printed on the figure.
- Text passes the layout check: no overlap, nothing under the minimum size, contrast met, everything inside the margin.
- One reading order: a title that states the finding, then the figure, then the notes.

## Define the look first

1. **`brief.md`:** the one finding the reader should leave with, the audience, where it is printed or posted and at what size.
2. **`data.json` or `outline.md`:** the numbers or the steps, exactly as supplied, with the source.
3. **`look.json`:** the style, at most 5 colours where each colour keeps one meaning, one type family in 3 sizes, the grid.
4. **From the person:** brand colours and fonts, required wording, the page or post size.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, a process diagram: goal: a five-step process a reader follows without a caption · look: 4 colours each with one meaning, one sans family in 3 sizes, left-to-right flow on a 12-column grid · fixed: the supplied step names, numbers and source line · checks: `measure.layout` with a 5 % safe margin, no overlap, minimum 12 px text at posted size, contrast at least 4.5; then seen: the finding is read in five seconds · judge at: the still at 0 seconds, at full size and at phone width · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-infographic-and-diagram`; the style file, here `docs/styles/flat-vector.md`; `render-box-pages` (for `web.snapshot`); `render-box-documents-diagrams` (for the diagram renderers); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with infographic and diagram"}`; `docs_list {q: "what number passes for infographic and diagram"}`; `docs_list {q: "what should I do first on infographic and diagram"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/figure/index.html` · `src/figure/figure.svg` · `src/data.json` · `src/diagram.mmd` · `assets/logo.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.snapshot` of the page in `src/figure/` at 0 seconds, as saved in the recipe; it writes one PNG. One pull is a few seconds by the operation's own estimate, not timed here. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At 0 seconds, at full size and at phone width: `measure.layout` on `src/figure/figure.svg` passes margin, overlap, minimum size and contrast; every number read back equals `src/data.json`. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change. For a bar chart, `measure.chart_truth` compares each bar's drawn length with `src/data.json` and counts the data values written in the figure.
**Ladder.** 1 grey boxes with the title and reading order, check: the finding is stated in the title; order approved · 2 real data and labels in one colour, check: every value equals the data file; layout check passes · 3 final palette and type (lookup), check: contrast and minimum size pass; each colour has one meaning · 4 icons, illustration or 3D figure (lookup), check: labels still pass; the figure does not outweigh the data · 5 PDF and print sizes, check: the PDF has the stated page size and live text · 6 build-on animation (lookup), check: the last frame equals the approved still. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: data, labels and type must be true. Not for a generator.

## Steps

1. **State the finding** as the title before drawing anything.
2. **Choose the form from the data's shape:** change over time is a line or a staircase, a share is a whole being split, a ranking is ordered bars, a process is a flow, a structure is a tree or a cutaway.
3. **Generate structure, then design.** A flow or graph can start from `mermaid.render`, `graphviz.render` or `d2.render` (nested containers, architecture) for the layout; a chart from D3 in a page; the final figure is an SVG in a page so text stays text.
4. **Size by arithmetic:** the figure takes about 80 percent of the width; labels sit beside what they name, not in a legend, where there is room.
5. **Snapshot** with `web.snapshot` at full size and at phone width.
6. **Measure** with `measure.layout` (safe margin, minimum text size, contrast, overlap) and read every number back against the data file.
7. **Export** the PDF with `web.pdf` (page size from the page's own CSS) and the SVG with `svg.render` to check it draws outside the browser. A multi-page print piece can be set in `typst.compile`.
8. **Ready layouts:** for a list, steps, a comparison or a tree, a page can load `vendor/infographic.min.js` (AntV Infographic) and render `infographic <template>` with a `data` block; snapshot at `at: 1` or later so it has drawn, then run `measure.layout` (every label found, no overlap). Its layouts are fixed: set the title and colours in its options, not by editing the SVG afterwards.
9. **Optional build-on:** when the reveal changes the chart's form (one total splitting into its parts, bars
   regrouping), animate it with Vizzu (`vendor/vizzu/vizzu.min.js`) seeked from the page's timeline; the last state
   is the approved still, checked with `measure.chart_truth`. Otherwise approve the still first, then reveal in order of hierarchy with `web.capture`; the last frame is the still.

A worked source-only world for the smallest version is in `examples/common/grid/infographic-and-diagram/` (written from reading, not run).

## Add complexity in this order

1. Title and reading order in grey.
2. Data drawn truthfully in one colour: zero baselines, equal scales.
3. Direct labels and the source line.
4. Palette and type.
5. Icons or one illustration.
6. A second size for another platform.
7. Build-on animation.

## Sub-kinds

- **Chart figure:** one chart, one finding; annotate the point that matters.
- **Flow and process:** 3 to 7 steps; arrows carry one meaning.
- **Labelled diagram or cutaway:** leader lines do not cross; labels align on a margin.
- **Timeline:** even time scale or a stated break.
- **Comparison:** same scale and same order on both sides.
- **Long infographic:** sections on a grid, one finding each, for scrolling.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Isometric and miniature (`isometric-and-miniature`) | core | Isometric process and system diagrams; labels on leader lines. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Whiteboard and notebook explainers; wobble on lines, never on numbers. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | Scientific plate and field-guide figures with hatching. | nothing |
| Flat vector (`flat-vector`) | core | The default: clean shapes, direct labels, one meaning a colour. | nothing |
| Motion graphics (`motion-graphics`) | core | The build-on version: reveal in order of hierarchy, ending on the still. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | Technical line diagrams with one line weight family. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | Editorial figures in two or three inks. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Product cutaways and exploded views with callouts. | nothing |
| Stylized 3D (`stylized-3d`) | works | A 3D cutaway with flat labels over it. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Illustrated maps and nature figures. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Cut-paper charts with soft shadows. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Number-led figures where the type is the chart. | nothing |
| Pixel art (`pixel-art`) | works | Game-style stat cards and maps. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Halftone editorial figures; keep labels solid. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Terminal-style readouts. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Archive-style charts for history pieces. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Interface-style readouts and schematics. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Retro broadcast statistics panels. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Rare for this project type; no worked example was found. | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Rare for this project type; no worked example was found. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Rare for this project type; no worked example was found. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. | nothing |

## Sound

None for a still. A build-on animation takes one soft cue per reveal at most.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Text size | `measure.layout` `min_font_px` | 12 px at posted size by default |
| Contrast | `measure.layout` `min_contrast` | at least 4.5 |
| Margin | `measure.layout` `safe_margin` | 5 percent |
| Values | read back against the data file | all equal |

## Not available yet

- A chart-to-code test (does the drawn chart return the same numbers when read back by a model): read the values from the SVG's own text today.
- A truth check for charts that are not bars (lines, areas, pies): `measure.chart_truth` reads bars only.
- Editable export to design tools.
