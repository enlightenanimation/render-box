---
name: render-box-physics-experiment-explainer
description: Teach one physics experiment by simulating it - a pendulum, a collision, a wave tank, an orbit, a spring - measuring its quantities from the simulation, checking them against theory, and explaining them with labels, live graphs and narration. Use it for "a pendulum video that shows the period does not depend on mass", "conservation of momentum with two carts", "a ripple tank interference demo", "Kepler's second law with a real orbit". Not for physics as spectacle, a general narrated explainer, or a research dataset figure.
---

# Physics experiment explainer

One classroom experiment simulated and filmed: a pendulum, a collision, a wave tank, an orbit or a circuit, its quantities measured from the simulation and checked against theory, then explained with labels, graphs and narration. Send physics made for spectacle (smoke, liquids, destruction) to `render-box-simulation-study`, an idea taught with no experiment to `render-box-explainer`, a research dataset shown truthfully to `render-box-scientific-dataset-visualization`, and an interactive lab a viewer plays with to `render-box-interactive-piece`.

## What done looks like

- A film of 30 seconds to 3 minutes at 1920x1080, 30 fps, with narration.
- One experiment, simulated with stated parameters (masses, lengths, g, time step).
- A measured quantity read from the simulation (period, momentum, wavelength, orbital area per time) and the theory value on screen, agreeing within the stated tolerance (1 percent by default).
- A live graph or value readout that matches the motion frame for frame.
- Labels and units on every quantity shown.

## Define the look first

1. **The law or effect** in one sentence, and the one quantity that proves it.
2. **The apparatus and parameters:** every value the simulation needs, with units.
3. **The solver:** `physics.run` for bodies, `orbit.run` for orbits, `waves.solve` for waves, `heat.grid` for heat.
4. **The check:** the theory formula and the tolerance.
5. **The style:** Motion graphics or Flat vector for classrooms; Photoreal or Stylized 3D for an apparatus on a bench.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked: goal: a 10-second pendulum showing its period against theory · look: the bob, its string and a period readout; a trace of angle against time · fixed: L, g and the start angle as stated · checks: the measured period within 1 percent of 2 pi sqrt(L/g) times the finite-amplitude factor; `media.probe` size and count; `measure.visual` frame 1 against the frame half a period later: changed, min_changed 0.01 (a small apparatus on a still bench; first against last can match, since the motion repeats) · judge at: frames 1, 150 and 300 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-physics-experiment-explainer`; the style file; `render-box-validation-against-experiment-or-theory`; `render-box-manim` (for `manim.render`); `render-box-speech` (for `audio.speak`); `render-box-vision-measure`. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with physics experiment explainer"}`; `docs_list {q: "what number passes for physics experiment explainer"}`; `docs_list {q: "what should I do first on physics experiment explainer"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/take.py` or `src/experiment.json` (parameters) · `src/script.md` (narration). Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `physics.run {model: ..., steps: ...}` (or `orbit.run`, `waves.solve`), then `sandbox.run {runtime: "python", entry: "src/take.py"}` or `manim.render` to draw from its trace. To change a take, edit the source and save a new version, never new arguments.
**Judge.** The measured quantity from the trace against theory within tolerance; `media.probe` size and count; `measure.visual` frame 1 against the frame half a period later, changed, min_changed 0.01; the readout on screen equals the trace at three frames. Then look and listen. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 the simulation alone and its measured quantity, check: within tolerance of theory · 2 the apparatus drawn from the trace, check: drawn positions equal the trace · 3 live graph and readout (lookup), check: graph equals trace at three frames · 4 narration on word times (lookup), check: each quantity is shown when named · 5 style pass and final render, check: frame 1 against half a period later changed. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the experiment is simulated and measured. Not for a generator.

## Steps

1. **State it.** The law, the quantity and the formula in `src/look.md`.
2. **Simulate.** Run the solver with the parameters; save the trace (time, positions, energies).
3. **Measure.** Compute the quantity from the trace (zero crossings, momentum sums, fitted wavelength); compare with theory; stop if outside tolerance.
4. **Draw.** The apparatus from the trace, never keyframed by hand.
   **Frame.** Aim the camera, or size the drawing, at the whole apparatus from its fixed point to the moving body's farthest reach, with a 10 % margin: in a pendulum the pivot and the bob at full swing both inside the picture, the bob at least a tenth of the frame height and its swing at least a fifth of the width. Check frame 1 before the style pass: the moving body is whole inside the frame and covers 1 % or more of it. A body cut by the edge or a speck on a wide bench reads under min_changed 0.01 whatever the motion, and leaves a style's ramp or palette a flat ground to work on.
5. **Graph.** A live plot and numbers from the same trace.
6. **Narrate.** `audio.speak`, then align words to reveals.
7. **Deliver.** `ffmpeg.run`, `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/physics-experiment-explainer/`.

## Add complexity in this order

1. The simulation and its measured number.
2. The apparatus drawn from the trace.
3. A live graph.
4. A second run with one parameter changed.
5. Narration.
6. A 3D bench and lighting.

## Sub-kinds

- **One-parameter comparison:** two runs side by side (two masses, two lengths).
- **Conservation check:** a running total that stays flat.
- **Wave demo:** sources, interference pattern, measured fringe spacing.
- **Orbit demo:** swept areas equal in equal times.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | True materials and light, as if photographed; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Stylized 3D (`stylized-3d`) | core | Simplified forms and a planned palette; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Flat vector (`flat-vector`) | core | Flat shapes, exact labels; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Motion graphics (`motion-graphics`) | core | Labels, arrows and values that build; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Toon and cel (`toon-and-cel`) | works | Flat tones with drawn outlines; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted or voxel forms; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | An orthographic miniature on a base; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Card or clay pieces on held frames; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A quick drawn line that boils; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Ink contours with hatching from tone; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Flat cut-out parts on bones; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words carry the piece; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Pure form and motion; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Glass and gloss surfaces; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Shader and generative (`shader-and-generative`) | works | One shader that draws the whole frame; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-stroke lines a plotter could draw; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Rendered elements set into filmed plates; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Anime (`anime`) | rare | Cel shading with painted light; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Painted surfaces over the true forms; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Soft washes over a clay render; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Pixel art (`pixel-art`) | rare | A small grid and a fixed palette; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Two tones and a dot pattern; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A broken screen signal; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Two or three colours and hard shadow; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | A film or archive print; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Panelled hard-surface forms; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | A broadcast tape look; the measured motion as the simulation computed it, within the stated tolerance of theory. | nothing |

No fit: Splat and scanned reality.

## Sound

A clear narrator at -16 LUFS, a quiet bed, small ticks on measured events.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Theory | the trace against the formula | within 1 percent unless stated |
| Sync | readout against trace | equal at three sampled frames |
| Change | `measure.visual` frame 1 against half a period later | changed, min_changed 0.01 |
| Files | `media.verify` | decode, size, length |

## Not available yet

- A circuit simulator for electricity demos; write the equations in the sandbox.
