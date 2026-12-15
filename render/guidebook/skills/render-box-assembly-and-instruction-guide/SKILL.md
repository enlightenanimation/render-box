---
name: render-box-assembly-and-instruction-guide
description: Make wordless assembly or installation instructions from a CAD model or meshes: a parts page, one step page per join with arrows and counts, line art as a print PDF, and an optional assembly animation. Use it for "IKEA-style instructions for our shelf", "how to assemble this kit", "installation steps for our product", "a quick start guide in pictures". Not for a product commercial (render-box-product-ad), a printable part (render-box-3d-print-and-cad-part) or an explainer (render-box-explainer).
---

# Assembly and instruction guide

Use it when someone must build or install the thing from the pages alone. A commercial goes to `render-box-product-ad`; designing a printable part to `render-box-3d-print-and-cad-part`; teaching how it works to `render-box-explainer`.

## What done looks like

- A parts page (each part drawn, counted, with its code) and one page per step, as PDF at the stated page size.
- Every step shows the parts it adds, their count, the direction of motion and the result; nothing appears before its step.
- Line art from the real model: same proportions, same hole positions; labels and counts pass the layout check.
- An optional animation of the same order, one step a beat, ending on the built product.

## Define the look first

1. **`brief.md`:** who assembles, the tools needed, page size, languages (pictures first, words only for warnings).
2. **`assembly.json`:** the steps: parts added, counts, fasteners, direction, warnings.
3. **`look.json`:** line weights (2 at most), one accent for the moving part, number style.
4. **From the person:** the CAD (STEP) or meshes, part codes, safety warnings required by law.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Plotter and geometric line art, a six-step shelf: goal: a first-time builder finishes the shelf from six pages without words · look: black line art in two weights, the moving part in one accent, big step numbers top left, part counts in circles · fixed: the real geometry, part codes and counts · checks: `measure.layout` on every page with a 5 % margin, 24 px numbers, no overlap; parts on each page read back equal `src/assembly.json`; then seen: each motion is read from the arrow alone · judge at: every page, and the animation at each step's last frame · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-assembly-and-instruction-guide`; the style file, here `docs/styles/plotter-and-geometric-line-art.md`; `render-box-blender` (for `blender.lineart_svg`); `render-box-documents-diagrams` (for `typst.compile`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with assembly and instruction guide"}`; `docs_list {q: "what number passes for assembly and instruction guide"}`; `docs_list {q: "what should I do first on assembly and instruction guide"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/assembly.json` · `src/scene.py` · `src/pages.typ` · `assets/product.step`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.lineart_svg` of the scene `src/scene.py` builds, at each step's frame, as saved in the recipe; it writes one SVG a step. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At every step page (pages 1 to 7 for a six-step shelf, the parts page first): `measure.layout` on the step SVG (margin, overlap, minimum size of numbers and counts, contrast); the parts and counts read back equal `src/assembly.json`; the animation's last frame of each step equals that page's view. Then look. Compare with the parent at the same pages. A fail names its cause and the direction of the next change.
**Ladder.** 1 parts page and step order as grey boxes, check: every part of `src/assembly.json` appears once · 2 line art from the model, check: proportions match the model; nothing appears before its step · 3 arrows, counts and accent (lookup), check: `measure.layout` passes on every page · 4 print PDF, check: page size and live text · 5 assembly animation (lookup), check: each step's last frame equals its page · 6 warnings and a second language, check: warnings pass the layout check. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: parts and order come from the CAD model. Not for a generator.

## Steps

1. **Order the build** in `src/assembly.json`: one join a step, fasteners counted.
2. **Explode the model** with `mesh.explode` (order by step) so each step has a start and an end pose.
3. **Draw each step** as line art with `blender.lineart_svg`; add arrows and counts in the SVG.
4. **Check every page** with `measure.layout`.
5. **Set the manual** in `typst.compile` with the parts page first.
6. **Optional animation:** `blender.render` the same poses in order; check with `media.verify`.

## Add complexity in this order

1. Parts page and step order in grey.
2. Line art from the model.
3. Arrows, counts and the accent.
4. Print PDF.
5. Assembly animation.
6. Warnings, languages and a wall poster version.

## Sub-kinds

- **Flat-pack furniture:** fasteners counted per step, a 1:1 screw scale on the parts page.
- **Installation guide:** the wall or mount drawn as context, tools shown.
- **Kit or toy build:** colour-coded bags, one bag a section.
- **Quick start card:** three to six steps on one page.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | A main route: the real geometry drawn clearly, step by step. Style step: blender.render (lit studio scene). | nothing |
| Stylized 3D (`stylized-3d`) | core | A main route: the real geometry drawn clearly, step by step. Style step: blender.render (stylized materials). | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | A main route: the real geometry drawn clearly, step by step. Style step: kit.isometric. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | A main route: the real geometry drawn clearly, step by step. Style step: image.hatch. | nothing |
| Flat vector (`flat-vector`) | core | A main route: the real geometry drawn clearly, step by step. Style step: svg.render. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | A main route: the real geometry drawn clearly, step by step. Style step: svg.strokes. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | A main route: the real geometry drawn clearly, step by step. Style step: image.palette_lock. | nothing |
| Toon and cel (`toon-and-cel`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: blender.render (toon shading). | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: blender.render (low-poly, nearest-neighbour textures). | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: image.boil. | nothing |
| Motion graphics (`motion-graphics`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: web.capture (eased motion page). | nothing |
| Kinetic typography (`kinetic-typography`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: web.capture (type moved on word times). | nothing |
| Pixel art (`pixel-art`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: image.pixel_clean. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: image.dither. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Works when the drawing stays exact; the style dresses the line, never the shape. Style step: blender.render (hard-surface). | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. Style step: image.anime_fx on the rendered frames. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. Style step: model.bake > blender.render. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Rare for this project type; no worked example was found. Style step: image.watercolour. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Rare for this project type; no worked example was found. Style step: image.torn_edge. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. Style step: puppet.render. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (abstract forms). | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (glass and liquid shaders). | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. Style step: glsl.render. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Rare for this project type; no worked example was found. Style step: image.datamosh. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare for this project type; no worked example was found. Style step: image.film_look. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. Style step: video.corner_pin (graphics tracked onto supplied footage). | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. Style step: splat.camera_path. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Rare for this project type; no worked example was found. Style step: glsl.render (scanlines and bloom). | nothing |

## Sound

None for the pages. The animation takes a soft click on each join.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Step numbers | `measure.layout` `min_font_px` | 24 px at print size |
| Line weights | look.json | 2 at most |
| Parts a step | read back | equal to the assembly file |
| Margin | `measure.layout` `safe_margin` | 5 percent |

## Not available yet

- An automatic assembly order from the CAD constraints: the order is written by hand in `src/assembly.json`.
- A check that an arrow's direction matches the motion: today it is looked at.
