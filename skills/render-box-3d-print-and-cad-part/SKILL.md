---
name: render-box-3d-print-and-cad-part
description: Make a real part from dimensions - a bracket, an enclosure, a knob, a gear blank, an adapter, a jig or a replacement piece - as a parametric script that builds an exact STEP file and a watertight STL, with its size, volume and solid count judged against the stated numbers and a dimensioned sheet. Use it for "a wall bracket for a 20 mm tube", "an enclosure for this board, 3 mm walls", "a printable phone stand", "a parametric knob with a D-shaft hole", "an STL of this part from the drawing". Not for a game model (render-box-3d-game-ready-model-and-prop) or a rendered product film (render-box-product-ad).
---

# 3D print and CAD part

Use it when the result must fit something real: the numbers are the look. A model for a game engine goes to `render-box-3d-game-ready-model-and-prop`; a film of a product to `render-box-product-ad`.

## What done looks like

- A parametric script whose named dimensions are at the top, in millimetres.
- `model.step` (the exact shape) and `model.stl` (watertight), with the facts file: valid, one solid unless stated, closed shells.
- Size, volume and solid count within the stated tolerances; every stated dimension listed against its measured value.
- Preview pictures from iso, front, side and top, and a one-page dimensioned sheet as PDF.
- A print note: orientation on the bed, where supports are needed, the thinnest wall.

## Define the look first

1. **`brief.md`:** what the part does, what it must fit (with those mating dimensions and their clearances), the material and the process (FDM, resin, CNC).
2. **`dims.json`:** every critical dimension with a tolerance, the overall size, the minimum wall, the hole sizes with fit (clearance or press).
3. **`look.json`:** only for the pictures: the style of the sheet and of any beauty render.
4. **From the person:** a drawing or photo with at least one known size, the printer's nozzle and bed size if printing.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Sci-fi and hard surface, a tube bracket: goal: a bracket that clamps a 20 mm tube to a wall with two M4 screws · look: every critical dimension within 0.1 mm; walls at least 2.4 mm; edges filleted 1 mm except the bed face; the sheet in thin technical line · fixed: tube diameter 20 mm, screw spacing 40 mm, M4 clearance holes 4.5 mm · checks: `cad.build` valid, 1 solid, watertight, size within 0.2 mm of 60 x 30 x 28; `measure.mesh_match` against the parent reports what changed; then seen: no thin slivers, flat bed face · judge at: the iso, front, side and top previews · trial limit: 3 branches a rung, 12 builds.
**Lookups.** `docs_list` then `docs_get` for: `render-box-3d-print-and-cad-part`; the style file, here `docs/styles/sci-fi-and-hard-surface.md`; `render-box-3d-assets` (for `cad.build`); `render-box-3d-code-eval` (for `measure.mesh_match`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with 3d print and cad part"}`; `docs_list {q: "what number passes for 3d print and cad part"}`; `docs_list {q: "what should I do first on 3d print and cad part"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/part.py` · `src/dims.json` · `src/sheet/index.html` · `assets/reference.png`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `cad.build` of `src/part.py` with the size, size tolerance, volume and solids of `src/dims.json` as saved in the recipe; it writes the STEP, the STL, a preview, facts and metrics. One pull has not been timed here. To change a take, edit the source and save a new version, never new arguments.
**Judge.** On the 4 previews (iso, front, side, top): the build's own metrics pass (valid, solid count, watertight, size, volume); `measure.mesh_match` of the new STL against the parent's shows change only where the edit was meant; each dimension in `src/dims.json` is listed against its measured value. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change. Before a print, `measure.printability` on `out/model.stl` gives bed fit, a closed surface, the thinnest wall, overhang area and the longest bridge against your printer's limits.
**Ladder.** 1 the bounding block with mating features only, check: mating dimensions within tolerance; one solid · 2 full body with walls and holes, check: valid and watertight; minimum wall met by construction · 3 fillets, chamfers and ribs (lookup), check: still one valid solid; size and volume within tolerance · 4 print preparation: bed face, orientation, split if too large, check: a flat bed face exists; fits the stated bed · 5 dimensioned sheet and pictures (lookup), check: every critical dimension appears on the sheet · 6 beauty render in the chosen style (lookup), check: the render matches the STL silhouette. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: dimensions and tolerances. Not for a generator.

## Steps

1. **Write the numbers first** in `dims.json`; anything not stated is asked for or marked as chosen.
2. **Script the part** in build123d (the engine `cad.build` runs): named parameters at the top, units millimetres, the result bound to `result`. Build from the mating features outward.
3. **Build** with `cad.build`, passing the expected size, tolerance, volume and solid count so the build judges itself. Read the blockers: invalid shape, open shell, wrong size.
4. **Look** at four views with `model.preview` (iso, front, side, top) on one `image.sheet`.
5. **Compare** with the parent version by `measure.mesh_match` (align none, so real dimensions are compared where they stand).
6. **Dimensioned sheet:** a page with the four previews and a table of stated against measured dimensions, printed with `web.pdf`.
7. **Optional:** `mesh.collision` when the part also goes into a simulation; a beauty render in Blender from the STL.

A worked source-only world for the smallest version is in `examples/common/grid/3d-print-and-cad-part/` (written from reading, not run).

## Add complexity in this order

1. Bounding block and mating features.
2. Body and walls.
3. Holes with fits; slots.
4. Fillets and chamfers.
5. Ribs, bosses, text.
6. Assemblies: two parts with a stated clearance.
7. A parameter table that makes a family of sizes.

## Sub-kinds

- **Bracket and mount:** screw holes with clearance; fillet the inside corner.
- **Enclosure:** wall thickness, lid lip, board standoffs, cable cutouts.
- **Knob, cap and adapter:** shaft fits (D-shaft flat, press fit minus 0.1 to 0.2 mm for FDM).
- **Jig and fixture:** datum faces first.
- **Replacement part from a photo:** one known size sets the scale; say which dimensions were estimated.
- **Parametric family:** one script, a table of sizes, one build a row.

**Checks and the drawing.** After `cad.build`, give its `out/model.stl` to `measure.printability` (bed fit, closed surface, thinnest wall, overhang, bridge) and to `cad.drawing`, which writes a three-view sheet in third-angle projection with the overall dimensions in mm as `out/drawing.svg`. The drawing dimensions the extents only and draws hidden edges solid: add hole and feature dimensions on a page over the SVG, then `web.pdf`.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | A beauty render of the part in its material, from the STL. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | The dimensioned sheet as thin technical line. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | The part itself is hard surface: chamfers, fillets, panel breaks from real dimensions. | printable tolerances are not checked by the look |
| Stylized 3D (`stylized-3d`) | works | Friendly product pictures of the part. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted decorative prints; the facets are the design. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Isometric assembly views; miniature and tabletop pieces. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | A patent-drawing style sheet. | nothing |
| Flat vector (`flat-vector`) | works | An assembly or instruction sheet with flat views. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Printable sculptural forms from formulas. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Renders of clear resin parts. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Rare for this project type; no worked example was found. | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Rare for this project type; no worked example was found. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Rare for this project type; no worked example was found. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | Rare for this project type; no worked example was found. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. | nothing |
| Motion graphics (`motion-graphics`) | rare | Rare for this project type; no worked example was found. | nothing |
| Kinetic typography (`kinetic-typography`) | rare | Rare for this project type; no worked example was found. | nothing |
| Pixel art (`pixel-art`) | rare | Rare for this project type; no worked example was found. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Rare for this project type; no worked example was found. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Rare for this project type; no worked example was found. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Rare for this project type; no worked example was found. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare for this project type; no worked example was found. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Rare for this project type; no worked example was found. | nothing |

## Sound

None.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Valid solid | `cad.build` metrics | valid, watertight, stated solid count |
| Overall size | `cad.build` `size` and `size_tolerance` | within the stated tolerance |
| Volume | `cad.build` `volume` and `volume_tolerance` | within the stated tolerance |
| Change from parent | `measure.mesh_match` | differs only where the edit was meant |

## Not available yet

- A slicer's own answer and support volume: `measure.printability` estimates wall, overhang and bridge from the mesh alone. `cad.drawing` projects from the STL triangles, not the exact STEP faces, and dimensions the overall extents only.
- A slicer: no G-code and no print-time estimate.
- A set of worked text-to-part examples to learn from.
- Drawings with true projected dimension lines: the sheet is previews plus a table.
