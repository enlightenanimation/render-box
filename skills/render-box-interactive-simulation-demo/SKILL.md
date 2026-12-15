---
name: render-box-interactive-simulation-demo
description: Build a page that runs a simulation live and lets a person change it: drag a planet and see the orbit, set a slit width and watch the diffraction pattern, push a robot arm in the browser. Use it for "an explorable page about how epidemics spread", "let students change the spring constant". Not for a film, a game with goals and levels, or a recorded run.
---

# Interactive simulation demo

Use it when a person wants a page that runs a simulation live and lets someone change it:
- "A page where I drag the planet and see the orbit change."
- "Let students set the slit width and watch the diffraction pattern."
- "Put our robot arm in the browser so people can push it."
- "A playable evacuation: move the door, watch the time."
- "An explorable post about how epidemics spread."

Not for: a film (`render-box-explainer-film-of-a-simulation`); a game with goals and levels (`render-box-game-or-toy-physics-prototype`);
a recorded run to scrub through (propose a recording viewer instead); a notebook lesson (Course lab and
tutorial).

**How this differs from the picture skill "Simulation study" and "Interactive piece".** Simulation study bakes
one take into frames. Here nothing is baked: the solver runs in the reader's browser, so it must be stable for
every setting a control allows, and it is verified by playing it.

## What done looks like

- One static folder: `index.html`, scripts, vendored libraries, no network requests, under about 10 MB (under
  25 MB with Pyodide).
- Runs at 60 steps of display a second on a laptop without a discrete GPU; the physics step is fixed and does
  not depend on frame time.
- Two to five controls with units and safe ranges, a reset, pause and single-step, and presets for known cases.
- Live read-outs of the quantity that proves the model (energy error, count, period, flow) with units.
- The page exposes `window.__game {step(dt), sendAction(name, down), getState(), actions}`.
- `interactive.play` passes: two runs from one seed give the same state hash tick by tick; no runtime errors;
  no softlock; assertions on state hold; screenshots match their references.
- The same initial condition gives the same numbers as the server-side run, within a stated tolerance.

## Define the target first

1. **What the reader should discover** in one sentence, and which control reveals it.
2. **The model and its reference**: equations, units, and a server-side run of the default preset
   (`physics.run`, `chem.run`, `crowd.run` or a `sandbox.run` script) whose numbers the page must reproduce.
3. **The invariant shown live** (energy, momentum, count, a known period).
4. **Controls**: each with unit, range and default; the range is where the solver stays stable.
5. **Runtime**: plain JavaScript solver; an engine (Rapier, Jolt, planck.js); MuJoCo's WebAssembly build for an
   MJCF model; or the Python model under Pyodide.
6. **Time**: fixed step `dt`, substeps a frame, and a displayed speed factor.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Verify the model off the page** and save the default preset's trace.
2. **Write the solver as a pure step function** `step(state, dt, params)` with seeded randomness. Symplectic or
   semi-implicit integration for mechanics; no dependence on `Date` or frame time.
3. **Wrap it** in `window.__game`: `getState()` returns positions, the invariant and the tick; `actions` lists
   the controls; `sendAction` changes them.
4. **Draw**: canvas 2D for up to a few thousand items, three.js (vendored) for 3D, 3Dmol.js for molecules.
   Software WebGL is what the test player has: keep shaders simple and probe float textures before relying on
   them.
5. **Controls and read-outs**: sliders with units, a graph of the invariant against time, vectors or a colour
   bar with units.
6. **Presets**: the verified default, one known analytic case, one "break it" case inside the safe range.
7. **Play it headless**: `interactive.play` with an input script: milestones on state keys, assertions at ticks (the invariant within its band where an `at_least` or `equals` can express it), DOM checks that read-outs show units, checkpoints at three ticks.
8. **Compare with the server run**: a `sandbox.run` script reads `out/play_log.jsonl` and the saved trace and reports the difference.
9. **Capture a teaser** with `web.capture` if a film clip is wanted.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the page matches a reference run within 1 percent at 3 settings; every control moves its quantity the right way) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (seconds 1, 5 and 10 of a scripted play) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with interactive simulation demo"}`; `docs_list {q: "what number passes for interactive simulation demo"}`; `docs_list {q: "what should I do first on interactive simulation demo"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/sim.js` · `src/play.json` (the scripted inputs) · `src/reference.json`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `interactive.play` on the page `src/index.html` with the inputs of `src/play.json` as saved in the recipe; writes the page's state log and screenshots at the scripted moments; about a minute.
**Judge.** At seconds 1, 5 and 10 of the scripted play: the state log is within 1 percent of the reference run at 3 settings; 0 console errors. `media.verify` on a `web.capture` clip of the same play: 10 s at 30 fps. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 the page runs one preset — check: loads with 0 console errors · 2 controls change parameters — check: each control moves its quantity in the right direction · 3 agreement with a reference run — check: within 1 percent at 3 settings · 4 readouts and plots (lookup) — check: every readout equals the state · 5 phones and slow devices (lookup) — check: 30 steps a second held. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: it runs live. Not for a generator.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | MuJoCo WebAssembly build not in the page kit; unproven inside `interactive.play` | `interactive.play` determinism and no runtime errors; default preset within tolerance of the `physics.run` trace |
| Wheeled and tracked robot | core | none large; Rapier is in the open image | `interactive.play` determinism and no runtime errors; default preset within tolerance of the `physics.run` trace |
| Custom mechanism and hardware design | core | no converter from a `cad.build` assembly to a browser physics world | `interactive.play` determinism; link lengths in the page equal the CAD dimensions |
| Rigid bodies and contact | core | engine difference between MuJoCo and Rapier limits how closely numbers match | determinism; momentum conserved in a frictionless preset; restitution preset matches e |
| Heat and diffusion | core | none large on the CPU path | determinism; stability limit dt <= dx2/(4 D) respected at slider extremes; total heat conserved |
| Molecules and particles | core | live force fields in the browser are limited to toy potentials (3Dmol.js plays a verified trajectory: `examples/molecule_player`) | determinism; live box: temperature read-out matches the thermostat target, speeds follow Maxwell-Boltzmann; player: frame count and atom count equal the trajectory |
| Waves, optics and fields | core | float render targets under software WebGL unproven; no shared lens model | determinism; double-slit preset fringe spacing lambda L/d; Courant limit respected at slider extremes |
| Orbits and many-body gravity | core | none large: a JS leapfrog is short; ephemeris data must be bundled | determinism; energy error bounded over the scripted run; circular preset period matches 2 pi sqrt(a3/GM) |
| Crowds, traffic and agents | core | none: `examples/crowd_twin` walks `crowd.run`'s out/start.json with the same step | determinism from the seed; count conserved; outcome statistic within the server run's spread |

Also works: Dexterous hand, Bimanual and mobile manipulator, Humanoid, Quadruped and legged robot, Drone and aerial vehicle, Road vehicle and driving, Articulated objects and furniture, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Structures under load, Human body and biomechanics. Rare: Boat and underwater vehicle, Soft and continuum robot, Fracture and destruction.

## Add complexity in this order

1. The step function and a text read-out of the invariant.
2. Drawing.
3. One control and reset.
4. Direct manipulation (drag a body, paint on a field).
5. Graphs and vectors.
6. Presets and a short text around the figure.
7. Performance work (typed arrays, spatial hashing, WebAssembly).
8. A second linked figure sharing the model.

## Sub-kinds

- **Mechanics toy**: pendulums, springs, collisions; planck.js or Rapier; energy bar.
- **Robot in the browser**: the MJCF model under MuJoCo WebAssembly, drag to perturb, sliders on actuators.
- **Orbit sandbox**: leapfrog N-body, drag to set velocity, trails, energy error read-out; real satellites with
  satellite.js.
- **Field painter**: a wave or diffusion grid stepped in a shader or typed arrays, brush input, probe graph.
- **Molecule viewer with motion**: 3Dmol.js playing a verified trajectory, or a small Lennard-Jones box stepped
  live with a temperature slider.
- **Agent explorable**: a grid or continuous agent model with two sliders and a chart of the outcome.
- **Python model in the page**: Pyodide runs the same script that was verified, with a thin JavaScript view.

## How it is verified

- Determinism, softlock, runtime errors, assertions, DOM and screenshot checks from `interactive.play`
  (`out/play.json`, `out/metrics.json`).
- Physics: the invariant stays inside its band over the scripted run; the default preset matches the
  server-side trace; one analytic preset matches its formula.
- Robustness: a scripted sweep of each control to both ends of its range ends with finite state.
- Units: every read-out's text contains its unit (DOM `contains` check).

## Benchmarks that exercise this

No catalogue entry scores a playable simulation page. Nearest in form: **highway-env** and **Duckietown Gym** (step, action, state: the same contract `window.__game` exposes) and **ALE** as the wrapper. `interactive.play` already gives the pass or fail core (determinism, softlocks, assertions). Requested: a set of twenty classic explorables with reference traces, scored by page-against-reference error.

## Toolkits

Sand, water and cloth toys: start from `examples/media_toy/index.html` (`particles.cpu` and `cloth.sim` tune and check it). Crowds: `examples/crowd_twin` (`crowd_step.mjs` is `crowd.run`'s step). Breakable walls: `examples/fracture_wall` (Rapier fixed joints that a contact force or a stretch breaks; pieces from `mesh.fracture`). A trained policy in the page: `examples/policy_play/index.html` (onnxruntime-web). A walking policy: `examples/policy_page` (MuJoCo WebAssembly and onnxruntime-web, `policy.onnx` and `io.json` beside it). Trajectories: `examples/molecule_player` (`3dmol`, the 3Dmol.js viewer). Copy the page's libraries from `/opt/tools/vendor/` beside `index.html`.

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `interactive.play`, `web.capture`, `web.snapshot`, `sandbox.run`, `physics.run`, `crowd.run`, `chem.run`;
skills `render-box-web-play`, `render-box-timefunc`, `render-box-game-engines-physics` (Rapier, Jolt, Phaser,
PixiJS, PlayCanvas in the open image); `/opt/tools/vendor/` holds MuJoCo WebAssembly, three.js, onnxruntime-web and 3Dmol.js.
To add: planck.js, Tweakpane, Pyodide,
satellite.js, spacekit; a page template that implements the `window.__game` contract with a fixed-step loop.

## Not available yet

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

## Not verified
- Whether MuJoCo's WebAssembly build runs inside `interactive.play`'s Chrome within its time limit.
- Whether assertions can express a tolerance band (the row lists `equals` and `at_least` only).
- Pyodide's start-up time under the player.
- Float render targets under SwiftShader.

Common failures and their fixes are in `lessons.md`.
