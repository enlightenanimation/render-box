---
name: render-box-course-lab-and-tutorial
description: Write a simulation lab or tutorial that teaches: a hand-out with starter code and an autograder, a worked walk-through, a notebook series, a workshop exercise the learner runs and a grader checks. Use it for "a lab on PID control of a pendulum", "a tutorial that builds a rigid-body solver from scratch". Not for a film that explains a result or a benchmark for agents.
---

# Course lab and tutorial

Use it when the deliverable **teaches**: a lab hand-out with starter code and an autograder, a worked
tutorial, a notebook series, a workshop exercise, a "build it from scratch" walk-through. The learner
runs it; the grader checks it.

Not for: a film that explains a result (`render-box-explainer-film-of-a-simulation`), or a benchmark for agents
(`render-box-benchmark-task-with-verifier`). A lab differs from a benchmark in one way that matters: the learner is
meant to succeed, so it carries hints, checkpoints and a worked solution.

## What done looks like

1. A lab folder: hand-out (PDF or notebook), starter code with marked gaps, a reference solution, an
   autograder, and an instructor note (time, prerequisites, common mistakes, marking scheme).
2. The **starter fails the autograder and the solution passes it**, each in a fresh `sandbox.run`.
3. It runs on the stated machine inside the stated time: default **CPU only, under 5 minutes of compute,
   no network**, so it works in a free notebook host.
4. Three to five learning objectives, each tested by at least one autograder check and one question.
5. Every check that fails prints what to look at, not only "wrong".
6. At least one check is physical, not textual: an energy drift bound, a period within 1% of the formula,
   a pose within a tolerance.
7. A learner who changes the seed or a parameter still passes with a correct method (the grader tests
   the method on hidden parameters, not one stored answer).

## Define the target first

- **Learner and prerequisite**: what they can already do.
- **Objectives**: "after this lab the learner can ..." with a verb that can be checked.
- **The one idea** the lab turns on, and the misconception it exposes.
- **Time**: reading, coding, compute. **Machine**: CPU or GPU, memory.
- **The ladder**: 4 to 7 checkpoints, each a small win that the next one builds on.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Write the reference solution first and run it: `physics.run` for a MuJoCo lab, `sandbox.run` for a
   from-scratch solver; keep `rows.npz` and the figures as ground truth.
2. Cut the gaps: remove the lines that carry the objectives; leave the plumbing. Mark each gap.
3. Write the autograder (`verify.py` or notebook tests): one check a checkpoint, hidden parameters, a
   message per failure. Reuse the benchmark verifier form (`{"reward": r}`) so a lab can become a task.
4. Prove it with `notebook.grade`: `submissions` are the starter, the solution and three classic wrong
   answers (sign error, wrong timestep, wrong frame) as notebooks or Python files; `tests` is the test_
   file; `must_pass` the solution, `must_fail` the rest. Each runs in a fresh Python; `grade.json` names
   the failing test and its message per submission. `lab_page` writes a page that runs the starter and
   tests in the student's browser with Pyodide (numpy cells only; MuJoCo labs grade on the machine).
5. Write the hand-out with `typst.compile` (PDF) or as a notebook; figures from the reference run;
   diagrams with `graphviz.render` or `mermaid.render`; one short animation with `manim.render` or the
   verification frames of `physics.measure {frames}` where motion explains the idea.
6. Time it on a cold machine; cut until it fits.
7. Package: a world version with `handout/`, `starter/`, `solution/` (instructor only), `grader/`.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the solution passes every check and the starter fails them; each exercise has one measurable answer) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (every exercise; every page of the handout) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with course lab and tutorial"}`; `docs_list {q: "what number passes for course lab and tutorial"}`; `docs_list {q: "what should I do first on course lab and tutorial"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/handout.typ` · `src/starter.py` · `src/solution.py` · `src/check.py` · `src/model.xml`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/check.py"}` as saved in the recipe; writes the check results for starter and solution as `checks.json`; seconds.
**Judge.** From `checks.json`: the solution passes 100 percent of the checks and the starter fails each one; three planted wrong answers each get their hint. `measure.layout` on the handout pages: 0 clipped figures. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 one exercise with its solution — check: the solution passes; the starter fails · 2 handout with figures — check: 0 clipped figures; step 1 fits on page 1 · 3 automatic check and hints — check: 3 wrong answers each get the right hint · 4 extension tasks (lookup) — check: each has one measurable answer · 5 instructor notes and timing — check: the time estimate fits the slot. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the lab runs. Not for a generator.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: success predicate (object within 2 cm of goal, gripper open) over >= 50 seeds |
| Wheeled and tracked robot | core | no lidar model, no navigation stack as an operation; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: goal reached within radius without collision (contacts measure), path length ratio |
| Quadruped and legged robot | core | no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: velocity tracking on hidden terrain seeds |
| Drone and aerial vehicle | core | no rotor aerodynamics or wind model as a sheet; thrust as actuators only; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: waypoints reached within radius, no crash, attitude limits kept |
| Rigid bodies and contact | core | no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: analytic answer: period, restitution height, friction cone angle, energy drift bound |
| Liquids | core | `particles.batch` is a water block on a ground plane: no obstacles, inflow or rigid coupling; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: dam-break front position against the published curve |
| Smoke, gas and aerodynamics | core | no CFD solver as an operation (OpenFOAM, SU2, lattice Boltzmann); no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: drag or lift coefficient, or a profile, within tolerance of a converged reference |
| Heat and diffusion | core | no heat solver as an operation; a script with scipy works for simple shapes; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: temperature at probes within tolerance of the analytic or reference field |
| Structures under load | core | no FEA solver as an operation; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: peak stress and deflection within tolerance of a converged reference |
| Orbits and many-body gravity | core | no N-body operation; REBOUND is GPL (separate program); no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: orbital elements after N periods within tolerance |
| Bimanual and mobile manipulator | works | no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: task predicate on both objects |
| Custom mechanism and hardware design | works | no assembly-with-joints output from `cad.build`; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: hidden load cases: range of motion reached, torque under limit, no self-collision |
| Humanoid | works | no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: upright and velocity tracking over N seeds |
| Road vehicle and driving | works | no tyre model, road network or traffic; CARLA-class simulators are GPU-heavy; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: lap or route completed, lane error bound, no contact |
| Soft bodies and elastic solids | works | no volumetric FEM solver with material models; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: deflection of a block or beam within tolerance of the reference solution |
| Molecules and particles | works | no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: energy, geometry or a rate within tolerance (`chem.measure` fault codes) |
| Waves, optics and fields | works | no wave or field solver as an operation; Meep is GPL (separate program); no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: field at probes or a resonance frequency within tolerance of the analytic value |
| Crowds, traffic and agents | works | `crowd.run` is social-force walking only: no vehicles, lanes or signals; no notebook runner or autograder operation; no browser-run packaging | starter fails, solution passes; physical check: flow rate, evacuation time band or collisions, over seeds |

Rare: Dexterous hand, Boat and underwater vehicle, Articulated objects and furniture, Soft and continuum robot, Cloth, rope and thin shells, Granular material and powders, Fracture and destruction, Human body and biomechanics.

## Add complexity in this order

A single worked example -> a fill-in-the-gap exercise with an autograder -> hidden-parameter grading ->
an open-ended extension with a rubric -> a sequence of labs sharing one model -> a browser-run version.

## Sub-kinds

| Area | Canonical labs (seen in course lists and tutorials) |
| --- | --- |
| Robot kinematics and dynamics | forward and inverse kinematics of a 2- to 6-joint arm, Jacobian, trajectory generation, a URDF or MJCF model from CAD |
| Control | PID on a pendulum or a balancing robot, LQR on a cart-pole, swing-up, MPC on a drone or a car |
| Mobile robots | differential-drive model with a sensor, odometry, mapping and navigation (the Nav2 lab) |
| Reinforcement learning | a custom Gymnasium environment (problem class, wrapper, `check_env`, then train), cart-pole, a walker, sim-to-real on a small robot |
| CFD | lid-driven cavity, flow past a cylinder, backward-facing step, an aerofoil with a mesh study, a 1D to 2D Navier-Stokes solver in steps |
| FEA | plate with a hole (stress concentration against 3.0), cantilever static and modal, truss, beam with distributed load, harmonic response |
| Molecular and particle | Lennard-Jones fluid, a water box, energy conservation against timestep |
| Physics | N-body with a symplectic integrator, wave equation, heat equation with an analytic check |

## How it is verified

Starter fails, solution passes, wrong answers get the right message, hidden parameters pass, compute time
under budget on CPU, every objective mapped to a check, and a read-through by a fresh reader (an agent
with only the hand-out) that completes the lab.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `sandbox.run`, `physics.run`, `physics.control`, `physics.measure`, `typst.compile`, `web.pdf`,
`manim.render`, `graphviz.render`, `mermaid.render`; in the image `gymnasium`, `robosuite`, `mink`
(per the physics skill, unprobed).

To add: nbgrader (BSD-3-Clause) or otter-grader (BSD-3-Clause) for notebook autograding; papermill
(BSD-3-Clause) to execute a notebook headless; jupytext (MIT) to keep notebooks as text in a world;
marimo (Apache-2.0, already in the index) for a reactive notebook that exports to a browser page;
`mujoco_wasm` (MIT) so a lab can run in a page. Reference material with open licences: MuJoCo's own
tutorial notebook (Apache-2.0), "12 steps to Navier-Stokes" (code BSD-3-Clause, text CC BY),
Modern Robotics code (MIT), PythonRobotics (MIT), Spinning Up (MIT), the manipulation and underactuated
course code (BSD-3-Clause).

## Benchmarks that exercise this

- **Gymnasium-Robotics (Fetch, Shadow Hand, Adroit, Franka Kitchen, Ant and Point Maze, MaMuJoCo)**: goal-distance success: the classic first lab in robot learning.
- **MuJoCo Playground**: reward terms and fall termination students can read and change.
- **PHYRE**: physics puzzles with a touch-for-3-seconds test; a model for intuition labs.
- **LLMPhy / TraySim**: predict stable or toppled, then run: the predict-then-simulate lab form.
- **BesiegeField (compositional machine design)**: build a machine and measure distance thrown: an open-ended design lab.
- **Physion / Physion++**: predictions scored against ground truth and human judgement.

## Not available yet

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
