---
name: render-box-exploded-view-assembly-film
description: Take a product or machine apart and put it back in order - parts fly out along their assembly axes in a numbered sequence, with labels, cut-aways and a parts list - from a CAD model or a mesh, as a film, stills or an instruction sheet. Use it for "an exploded view of our speaker", "show how the gearbox goes together", "assembly instructions for this flat-pack chair", "a teardown animation of the phone". Not for a product hero ad, a single part made for printing, or a game prop.
---

# Exploded-view assembly film

A product or machine taken apart and put back in order: parts fly out along their assembly axes, labelled, with cut-aways and a numbered sequence, from CAD or a mesh, as a film, stills or an instruction sheet. Send a product sold by its looks to `render-box-product-ad`, one part designed for manufacture or printing to `render-box-3d-print-and-cad-part`, a game-ready prop to `render-box-3d-game-ready-model-and-prop`, and a diagram with no 3D parts to `render-box-infographic-and-diagram`.

## What done looks like

- A film of 10 to 40 seconds at 1920x1080, 24 or 30 fps: assembled, exploded, held, reassembled.
- Stills: the exploded view and the assembled view, 3840x2160 PNG, and a line-drawing sheet when asked.
- Every part moves along its own assembly axis, in assembly order, with no part passing through another (`measure.clearance`).
- Each part labelled with its name or number; a parts list matching the labels.
- The assembled pose returns exactly to the starting pose.

## Define the look first

1. **The model:** CAD (STEP) or a mesh with parts named; one object per part.
2. **The order:** the assembly sequence, as a list of part names, inner to outer or as the instructions say.
3. **The axes:** each part's line out. `mating: touching` finds them from the faces that touch; a `mates` file names the part each sits on and, where the faces cannot say, its axis. Without either, parts fly from the assembly centre.
4. **The labels:** names or numbers, leader lines, a parts list.
5. **The style:** Photoreal 3D for products, Plotter or Flat vector for instructions, Isometric for manuals, Sci-fi hard surface for machines.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked: goal: a 6-second explode and hold of a four-part assembly · look: parts move outward along their axes in order, eased, then hold; labels follow their parts · fixed: the parts and their names as supplied · checks: `mesh.explode` reports every part moved and returns the assembled pose at frame 1; `measure.clearance` finds no overlap at any frame; `measure.visual` first frame against last: changed, min_changed 0.05 · judge at: frames 1, 24 and 48 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-exploded-view-assembly-film`; the style file; `render-box-3d-print-and-cad-part` (for `cad.build`, `cad.drawing`); `render-box-blender`; `render-box-vision-measure`. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with exploded-view assembly film"}`; `docs_list {q: "what number passes for exploded-view assembly film"}`; `docs_list {q: "what should I do first on exploded-view assembly film"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/parts.obj` (named parts) or `src/build_assembly.py` (CAD) · `src/order.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `mesh.explode {model: "src/parts.obj", order_names: [...], frames: 48}`; then `blender.render` of the keys it writes, or `cad.drawing` of its end pose. To change a take, edit the source and save a new version, never new arguments.
**Judge.** `mesh.explode` returns per-part offsets: every part moves, frame 1 equals the assembled pose; `measure.clearance` at every key finds no overlap; `measure.visual` first against last frame, changed. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey parts exploding on one axis, check: no overlap, order as listed · 2 per-part axes, then stagger only if every key stays clear, check: no part crosses another at any key · 3 labels and leader lines (lookup), check: every label stays on its part · 4 materials and light, check: parts read apart at 540 px · 5 cut-away and reassembly, check: last frame equals first. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: parts and order come from the model. Not for a generator.
**Sources.** `world.render.json` · `src/look.md` · `src/parts.obj` (named parts) or `src/build_assembly.py` (CAD) · `src/order.json` · `src/mates.json` when the touching faces do not say every line. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `mesh.explode {model: "src/parts.obj", mating: "touching", order_names: [...], frames: 48}`; then `blender.render` of the keys it writes, or `cad.drawing` of its end pose. To change a take, edit the source and save a new version, never new arguments.
**Judge.** `mesh.explode` returns per-part offsets: every part moves, frame 1 equals the assembled pose, every mate's `drift_max` is zero and `clears` is true; `measure.clearance` at every key finds no overlap; `measure.visual` first against last frame, changed. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey parts exploding on one axis, check: no overlap, order as listed · 2 per-part axes, then stagger only if every key stays clear, check: no part crosses another at any key · 3 labels and leader lines (lookup), check: every label stays on its part · 4 materials and light, check: parts read apart at 540 px · 5 cut-away and reassembly, check: last frame equals first. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice.

## Steps

1. **Parts.** One object per part with its name; from CAD with `cad.build`, from a mesh split by part.
2. **Order and mates.** Write `src/order.json`; inner parts out first unless the instructions say otherwise. Use `mating: touching`; write `src/mates.json` (`[{part, on, axis?}]`) only for a pair whose faces do not touch exactly or a part that is shut in.
3. **Explode.** `mesh.explode` with frames, factor and stagger; read its offsets, end pose and the `mates` list: each mate's line, kind (`face` lifts off, `slide` runs along a shaft or rail), drift and clearance.
4. **Check.** `measure.clearance` at every key: no part passes through another; fix the order or axis, never the mesh.
5. **Labels.** Numbers and leader lines that follow the parts; a parts list on a card.
6. **Render.** `blender.render` for 3D styles, `cad.drawing` for line sheets.
7. **Deliver.** `ffmpeg.run`, `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/exploded-view-assembly-film/`.

## Add complexity in this order

1. Two parts on one axis.
2. All parts in order.
3. Stagger and easing.
4. Labels and a parts list.
5. Cut-away sections.
6. Reassembly and a final hold.

## Mates

A mate ties a part to the part it sits on. With mates, a part moves relative to its parent only along one straight
line, and the parent's own move carries it, so the pair's faces stay aligned at every frame however the stagger
times them; a gear never leaves its shaft's axis. `mating: touching` reads the line from the faces that touch:
the free direction no contact normal blocks. A lid lifts straight off (`face`); a gear, peg or drawer runs out
along itself (`slide`). Each group's root is its largest part, which moves from the assembly centre as before.

- Faces must coincide within `mate_tol` (default 1e-4 of the assembly's diagonal); a CAD export meets this, a
  sculpted mesh often does not: give that pair in `src/mates.json` with its axis.
- A part shut on every side has no line out and fails by name; open the model or give its axis.
- Mates keep each pair aligned; they do not stop a part passing through a third part. `measure.clearance` still
  checks every key.

## Sub-kinds

- **Instruction sheet:** numbered line drawings, one step a panel.
- **Product teardown film:** photoreal, slow explode, materials true.
- **Manual cut-away:** isometric, one half cut away.
- **Machine breakdown:** many parts in groups, each group exploding in turn.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | True materials and light, as if photographed; each part at its true shape, moving on its assembly axis. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | An orthographic miniature on a base; each part at its true shape, moving on its assembly axis. | nothing |
| Flat vector (`flat-vector`) | core | Flat shapes, exact labels; each part at its true shape, moving on its assembly axis. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | Single-stroke lines a plotter could draw; each part at its true shape, moving on its assembly axis. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Panelled hard-surface forms; each part at its true shape, moving on its assembly axis. | nothing |
| Stylized 3D (`stylized-3d`) | works | Simplified forms and a planned palette; each part at its true shape, moving on its assembly axis. | nothing |
| Toon and cel (`toon-and-cel`) | works | Flat tones with drawn outlines; each part at its true shape, moving on its assembly axis. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted or voxel forms; each part at its true shape, moving on its assembly axis. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A quick drawn line that boils; each part at its true shape, moving on its assembly axis. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Ink contours with hatching from tone; each part at its true shape, moving on its assembly axis. | nothing |
| Motion graphics (`motion-graphics`) | works | Labels, arrows and values that build; each part at its true shape, moving on its assembly axis. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words carry the piece; each part at its true shape, moving on its assembly axis. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Pure form and motion; each part at its true shape, moving on its assembly axis. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Glass and gloss surfaces; each part at its true shape, moving on its assembly axis. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two or three colours and hard shadow; each part at its true shape, moving on its assembly axis. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Rendered elements set into filmed plates; each part at its true shape, moving on its assembly axis. | nothing |
| Anime (`anime`) | rare | Cel shading with painted light; each part at its true shape, moving on its assembly axis. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Painted surfaces over the true forms; each part at its true shape, moving on its assembly axis. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Soft washes over a clay render; each part at its true shape, moving on its assembly axis. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Card or clay pieces on held frames; each part at its true shape, moving on its assembly axis. | nothing |
| Pixel art (`pixel-art`) | rare | A small grid and a fixed palette; each part at its true shape, moving on its assembly axis. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Two tones and a dot pattern; each part at its true shape, moving on its assembly axis. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A broken screen signal; each part at its true shape, moving on its assembly axis. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | A film or archive print; each part at its true shape, moving on its assembly axis. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | A scanned real place or object; each part at its true shape, moving on its assembly axis. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | A broadcast tape look; each part at its true shape, moving on its assembly axis. | nothing |

No fit: 2D cut-out and rigged puppet, Shader and generative.

## Sound

Soft mechanical clicks on each part arriving, a calm bed; a narrator only for instructions.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Overlap | `measure.clearance` | no part passes through another |
| Return | the explode offsets | the last frame equals the assembled pose |
| Mates | `explode.json` `mates` | every `drift_max` under 1e-9 of the model's units; every `clears` true |
| Labels | a look at 540 px | every label legible and on its part |
| Files | `media.verify` | decode, size, length |

## Not available yet

- Automatic part order from CAD constraints.
