---
name: render-box-molecular-and-cellular-animation
description: Make molecules, proteins and cells visible - structures from real coordinates, motion from a trajectory or a simulation, scale and time stated - in ball-and-stick, space-filling, surface or cartoon forms, as a film or a still for a paper or a lesson. Use it for "a spinning render of this protein from the PDB", "a movie of my MD trajectory", "an enzyme binding its substrate for a lecture", "inside a cell, for a biology class". Not for a reaction explained as a lesson with no structures, a dataset field, or a sci-fi abstract.
---

# Molecular and cellular animation

Molecules, proteins and cells made visible: structures from real coordinates, motion from a trajectory or a simulation, scale and time stated, in ball-and-stick, surface or cartoon forms, as a film or a still for a paper or a lesson. Send a field or volume dataset to `render-box-scientific-dataset-visualization`, an idea taught with no real structures to `render-box-explainer`, abstract forms with no data to `render-box-seamless-loop-and-generative-artwork`, and chemistry computed for numbers alone to `render-box-chemistry`.

## What done looks like

- A film of 10 to 60 seconds at 1920x1080, 30 fps, or a 3000x3000 still.
- Atoms at their real coordinates; bond lengths from the structure within 0.05 angstrom.
- A scale bar (nm or angstrom) and a time stamp when motion is real (ps, ns), or a note when it is illustrative.
- Element colours from one convention (CPK) unless the brief sets another, stated in a legend.
- The structure source (PDB id, file or SMILES) on an end card.

## Define the look first

1. **The structure:** PDB id, file, SMILES or a trajectory; what is real and what is illustrative.
2. **The representation:** ball-and-stick, space-filling, ribbon or surface; one per element of the story.
3. **The motion:** trajectory frames, a computed conformer path, or a camera move only.
4. **The scale and time:** units on screen.
5. **The style:** Photoreal or Glass for covers; Stylized 3D or Motion graphics for teaching.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked: goal: a 6-second turn of one small molecule in ball-and-stick · look: CPK colours, soft studio light, a scale bar in angstrom · fixed: the structure as supplied · checks: `chem.measure` bond lengths within 0.05 angstrom of the source; `media.probe` size and count; `measure.visual` first against a middle frame: changed · judge at: frames 1, 90 and 180 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-molecular-and-cellular-animation`; the style file; `render-box-chemistry` (for `chem.run`, `chem.measure`); `render-box-blender`; `render-box-vision-measure`. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with molecular and cellular animation"}`; `docs_list {q: "what number passes for molecular and cellular animation"}`; `docs_list {q: "what should I do first on molecular and cellular animation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/structure.json` (source id or SMILES) · `src/molecules.bpy.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `chem.run` for the structure or trajectory, then `blender.render {script: "src/molecules.bpy.py"}`. To change a take, edit the source and save a new version, never new arguments.
**Judge.** `chem.measure` bond lengths against the source; `media.probe` size and count; `measure.visual` first against middle frame, changed; the scale bar against a measured distance. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 the structure in ball-and-stick, check: bonds within 0.05 angstrom · 2 the camera turn, check: scale bar true · 3 representation changes (lookup), check: atoms keep their positions through the change · 4 trajectory motion (lookup), check: frame times stated · 5 light, legend and end card, check: source named. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: structures from real coordinates. Not for a generator.

## Steps

1. **Structure.** `chem.run` from the id, file or SMILES; save coordinates.
2. **Check.** `chem.measure` bond lengths and angles against the source.
3. **Represent.** Ball-and-stick, space-filling or surface from the coordinates; CPK legend. For a protein or nucleic acid (.pdb, .cif), pass the files as `blender.render`'s `molecules` (up to 16): Molecular Nodes imports each in its spheres style before your script, and the script restyles it (`cartoon`, `ribbon`, `surface`, `ball_and_stick`, `sticks`) through `mn.session.get_session().match(obj).add_style(...)`. Read `out/molecules.json`: every file's atoms, elements, positions and declared bonds must match the scene, or the call stops as `MOLECULE_MISMATCH`.
4. **Motion.** Trajectory frames or a camera move; state time.
5. **Render.** `blender.render` with the molecules script.
6. **Words.** Scale bar, time stamp, source card.
7. **Deliver.** `ffmpeg.run`, `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/molecular-and-cellular-animation/`.

## Add complexity in this order

1. One molecule, one view.
2. A turn.
3. A second representation.
4. Trajectory motion.
5. Several molecules meeting.
6. A cell-scale context shot.

## Sub-kinds

- **Cover still:** one high-sample frame of a protein surface.
- **Trajectory movie:** MD frames with a time stamp.
- **Mechanism lesson:** substrate meets enzyme in steps, labelled.
- **Cell tour:** illustrative cell-scale scene, marked as illustrative.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | True materials and light, as if photographed; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Stylized 3D (`stylized-3d`) | core | Simplified forms and a planned palette; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Motion graphics (`motion-graphics`) | core | Labels, arrows and values that build; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Glass and gloss surfaces; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Toon and cel (`toon-and-cel`) | works | Flat tones with drawn outlines; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted or voxel forms; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | An orthographic miniature on a base; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Painted surfaces over the true forms; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Soft washes over a clay render; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Ink contours with hatching from tone; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Flat vector (`flat-vector`) | works | Flat shapes, exact labels; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words carry the piece; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Pure form and motion; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Shader and generative (`shader-and-generative`) | works | One shader that draws the whole frame; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-stroke lines a plotter could draw; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two or three colours and hard shadow; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Panelled hard-surface forms; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Anime (`anime`) | rare | Cel shading with painted light; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Card or clay pieces on held frames; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | A quick drawn line that boils; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Pixel art (`pixel-art`) | rare | A small grid and a fixed palette; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Two tones and a dot pattern; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A broken screen signal; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | A film or archive print; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rendered elements set into filmed plates; atoms and bonds at real coordinates with scale and time stated. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | A broadcast tape look; atoms and bonds at real coordinates with scale and time stated. | nothing |

No fit: 2D cut-out and rigged puppet, Splat and scanned reality.

## Sound

A soft bed; a narrator for lessons; no sound effects on atoms.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Bonds | `chem.measure` against the source | within 0.05 angstrom |
| Scale | scale bar against a measured distance | within 2 percent |
| Change | `measure.visual` | changed, min_changed 0.05 |
| Files | `media.verify` | decode, size, length |

## Not available yet

- A reader for large trajectory formats beyond what `chem.run` writes.
