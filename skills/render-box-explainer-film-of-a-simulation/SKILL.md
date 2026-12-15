---
name: render-box-explainer-film-of-a-simulation
description: Make a film that shows what a simulation found, with every number on screen taken from the data: a protein opening, a chaotic three-body orbit, an evacuation study, a standing wave, a robot fall test. Use it for "a 60-second film of why three bodies are chaotic", "animate our evacuation study". Not for a good-looking physics shot with no claim, an interactive page, a PDF report or a lesson with exercises.
---

# Explainer film of a simulation

Use it when a person has, or asks for, a simulation and wants a film that shows what it found:
- "Show how this protein opens, from my trajectory."
- "A 60-second film of why three bodies are chaotic."
- "Animate our evacuation study for the client."
- "Show the standing wave in this cavity with the numbers."
- "Explain the robot's fall test: what failed and when."

Not for: a good-looking physics shot with no claim behind it (the picture skill "Simulation study": it picks the
prettiest take and may exaggerate); a page people play with (`render-box-interactive-simulation-demo`); a PDF with plots
(`render-box-engineering-report-with-plots`); a lesson with exercises (`render-box-course-lab-and-tutorial`).

**How this differs from "Simulation study".** There the picture is the deliverable and physics serves it. Here
the run is the deliverable and the film may not change it. Every number, curve and colour on screen is read
from the run's files; nothing is re-simulated for looks; if a shot needs a clearer case, that is a new verified
run, not an edit.

## What done looks like

- 30 to 120 seconds, 16:9 at 1080p (vertical cut on request), H.264 MP4, plus a manifest beside it.
- One claim, stated in the first 10 seconds, and the evidence for it on screen.
- Every shot of simulation data carries: the quantity and unit of each axis or colour, a clock in simulated
  time with its unit, and the playback factor ("1 s of film = 5 ps", "x 1,000,000 slower", "x 3 exaggerated
  size").
- The film's manifest (`film_facts.json`) lists, per shot: source file and hash, frame-to-time mapping, colour
  map name and range, any exaggeration, and each number shown with the file and key it came from.
- Checks pass: the source run's own verdict is "pass"; `measure.layout` finds no cut-off or overlapping text;
  every number in the manifest equals the source value to the shown precision.

## Define the target first

Write into the world before any frame:
1. **The claim** in one sentence and the measure that supports it (a period, a drift, a time to exit, an RMSD).
2. **The verified run**: which call produced it and which measure file says it passed. No pass, no film.
3. **Time mapping**: simulated seconds per film second, per shot. Real time when the event is human-scale;
   otherwise a stated factor. Never change the factor inside a shot without showing it.
4. **Space mapping**: metres per screen width, and any exaggeration (atom radii, planet sizes, displacements
   multiplied) stated on screen.
5. **Colour**: one map per quantity for the whole film, range fixed from the whole run. Sequential for
   magnitudes (viridis, batlow), diverging only around a meaningful zero (vik, balance), cyclic for phase
   (romaO, twilight). No rainbow.
6. **Shots**: establish the system, show the event at a readable speed, show the measure as a curve drawing in
   step with the event, end on the number.
7. **Narration and sound**: narration says what the colour and the clock mean; sound cues come from events in
   the data (`foley.events` takes `physics.run` measures).

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Check the run.** Read its measure file (`physics.measure`, `chem.measure`, `crowd.run`'s
   `out/measures.json`, or the script's own conservation numbers). Stop if it failed.
2. **Pick frames from data, not by eye.** Compute where the event is (peak, crossing, first contact) in
   `sandbox.run` and write the shot list with simulated times.
3. **Draw the data**, one of:
   - 3D bodies: `physics.keys` (model, trace, row; `contacts` for force glyphs) writes `keys.gltf`, every body keyed
     from `rows.npz`; the scene script imports it (`bpy.ops.import_scene.gltf`) or parents its own film assets to the
     imported body objects, `blender.preview` for three sampled moments,
     then `blender.render` as one call;
   - molecules: `blender.render` with `molecules` for a structure; a trajectory is read by the script from
     `traj.extxyz` (frame n = MD step n x stride);
   - fields and particles in 2D: frames written by matplotlib in `sandbox.run` with the scalar bar and clock
     drawn from the arrays;
   - curves, vectors, equations: `manim.render` with `trace: true`, plotting the run's arrays;
   - a closed-form field: `glsl.render` (no stored state: time must be an explicit formula);
   - a browser view (3Dmol.js, three.js): a page drawn as a function of time, `web.capture`.
4. **Burn in the facts.** Clock, units, playback factor, colour bar: generated from the same arrays as the
   picture, in the same script, so they cannot disagree.
5. **Write `film_facts.json`** from that script.
6. **Assemble** with `ffmpeg.run`; slow motion by rendering more saved frames, not by `video.interpolate` (interpolated states were never simulated: if used, say "interpolated" on screen).
7. **Measure.** `measure.layout` on Manim traces; `measure.cuts`; a `sandbox.run` check that compares every number in `film_facts.json` with its source.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the number on screen equals the simulated number; the event is visible at its marked frame; labels inside a 5 percent safe margin) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (frames 1, 60, 120, 180 and 240) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with explainer film of a simulation"}`; `docs_list {q: "what number passes for explainer film of a simulation"}`; `docs_list {q: "what should I do first on explainer film of a simulation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/model.xml` · `src/build_scene.py` · `src/shots.json` · `src/labels.json` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `blender.render {script: "src/build_scene.py", frame_start: 1, frame_end: 240, samples: 16}` as saved in the recipe; writes 240 frames; a few minutes at this quality.
**Judge.** Frames 1, 60, 120, 180 and 240 on one `image.sheet`: the event is at its marked frame. `measure.layout` on the labelled frames: text inside a 5 percent safe margin. Every value on screen equals the simulation's data within rounding. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 the simulation is right first — check: its number agrees with its study within tolerance · 2 grey previs with final timing — check: the event is visible at the marked frame · 3 one look frame — check: labels pass the layout check at phone size · 4 annotations, plots and slow motion (lookup) — check: every value on screen equals the data · 5 sound and narration (lookup) — check: `media.verify` on duration and audio. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for the narration voice. Not for the picture, whose every number comes from the run: use the code route. Hosted route: narration (speech) > picture from the run in code.

## Systems

Core: Fixed-base arm and gripper, Custom mechanism and hardware design, Humanoid, Quadruped and legged robot, Rigid bodies and contact, Liquids, Heat and diffusion, Molecules and particles, Waves, optics and fields, Orbits and many-body gravity, Crowds, traffic and agents. Also works: Dexterous hand, Bimanual and mobile manipulator, Wheeled and tracked robot, Drone and aerial vehicle, Road vehicle and driving, Articulated objects and furniture, Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Smoke, gas and aerodynamics, Granular material and powders, Fracture and destruction, Structures under load, Human body and biomechanics. Rare: Boat and underwater vehicle.

## Add complexity in this order

1. The run and its pass.
2. One static annotated frame at the key moment (already useful).
3. The event in time with the clock and factor.
4. The measure curve synchronised with the event.
5. A comparison (with and without, coarse and fine, simulation and experiment) on the same axes and colour range.
6. Camera movement, only where it explains depth.
7. Narration, sound from events, grade.

## Sub-kinds

- **Molecular film**: cartoon or surface styles for proteins, ball-and-stick for small molecules; thermal jitter
  smoothed only if stated; one frame = a stated number of ps.
- **Orbit film**: log or exaggerated sizes stated; trails show history; the energy error curve is the proof.
- **Field film**: 2D field with fixed colour range; phase with a cyclic map; a probe point plotted beside it.
- **Crowd or traffic film**: top view with density colour and a flow counter; then a ground-level shot from
  tracks through previs.
- **Robot test film**: the rollout with contact markers and the measure that failed, frozen at the failure.
- **Body film**: the skeleton with joint-angle curves; muscles coloured by activation 0 to 1.
- **Method explainer**: how the solver works (grid, step, stability) with a small live run as the picture.

## How it is verified

- Source: the run's measure verdict and hash appear in the manifest.
- Fidelity: numbers on screen equal source values; clock equals frame index x stride x dt / fps mapping.
- Colour: the map is on the allowed list and the range is constant across the shot.
- Legibility: `measure.layout` (text in frame, contrast, no overlap).
- Honesty: every exaggeration and every interpolated or illustrative shot is labelled.

## Benchmarks that exercise this

No catalogue entry scores a film of a simulation. Nearest: **ALE** (any deliverable can be a task folder with a verifier that reads the film and its facts file) and **BuildArena** (scores the simulated result, not its presentation). The row needs its own check: read the film back and compare labels, colour bar and clock with the run. Requested: a small "sim film" set of ten cases with known numbers (dam break, erf profile, Kepler period, double slit), scored by that read-back.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `blender.render`, `blender.preview`, `manim.render`, `glsl.render`, `web.capture`, `sandbox.run`,
`ffmpeg.run`, `measure.layout`, `measure.trace`, `measure.cuts`, `foley.events`; skills `render-box-chemistry`,
`render-box-manim`, `render-box-timefunc`.
To add: PyVista (off-screen 3D fields with scalar bars) as a field-to-frames operation (not built); cmcrameri and cmocean; Molecular Nodes
trajectory loading in `blender.render`; a film-against-data check (not built) check that reads `film_facts.json`.

## Not available yet

No operation exists yet for these, which the text marks (not built): a field-to-frames operation; a film-against-data
check. Where a step names one, take the route it gives for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

## Not verified
- The skill `render-box-manim` says Manim is for inserts, never a full-frame explainer shot. This skill
  needs full-frame data plots; the conflict is undecided.
- Whether matplotlib frame writing in `sandbox.run` is fast enough for 3,000 frames (no timing run).
- PyVista needs OSMesa or EGL in the image (unprobed).

Common failures and their fixes are in `lessons.md`.
