---
name: render-box-single-simulation-study
description: Answer one question about one physical situation with a number, a plot and a short film: will it tip, how far does it slide, what torque is needed, how long until it stops. Use it for "does this cabinet tip when the drawer opens", "how fast does the ball leave the ramp". Not for many variants, a search for what breaks it, matching a measurement, or a film with no question.
---

# Single simulation study

Use it when a person has one question about one physical situation and wants a number, a plot and a
short film of it: will it tip, how far does it slide, what torque is needed, how long until it
stops, what happens if I let go.

Not for: many variants (`render-box-parameter-sweep-robustness-and-design-optimisation`), finding what breaks it
(`render-box-parameter-sweep-robustness-and-design-optimisation`), matching a measurement (`render-box-system-identification-and-parameter-fitting`, `render-box-validation-against-experiment-or-theory`), or a
film with no question (`render-box-explainer-film-of-a-simulation`).

## What done looks like

- **The answer**: a number with unit and tolerance, or a yes or no with its margin.
- **One plot** of the quantity over time with the event marked.
- **A convergence line**: the same answer at half the timestep, and the difference.
- **A sanity line**: one conserved quantity or one analytic sub-case that agrees.
- **The model and the call**: MJCF, meshes, seed, the operation's parameters, `report.json`.
- A few frames or a short clip that show what happened.

## Define the target first

Write the question as a measurable quantity before any modelling: quantity, unit, where and when it
is read, the tolerance that makes the answer useful. Then write what could make the simulation lie
for this question (soft contact for an impact force; friction model for a slip threshold; timestep
for a fast spin) and choose the check that covers it.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Smallest model.** Bodies as primitives with real masses, joints, then actuators only if the
   question needs them. SI units, Z up. Author the MJCF by hand or in `sandbox.run`.
2. **Dry run**: `physics.run`, 1 row, a few hundred steps, `frames: 4`. Look before measuring.
3. **Run**: `physics.run` with `measures` chosen for the question (`energy`, `penetration`,
   `contacts`, `limits`, `speed`, `displacement`, `upright`) and a `stride` fine enough to see the
   event (`stride: 1` around an impact).
4. **Controlled input?** If the question involves a controller or a timed action, use a
   `physics.control` session; `physics.run` holds `ctrl` constant.
5. **Measure again without stepping**: `physics.measure` on `rows.npz` for another body or measure.
6. **Quantities the measures lack** (joint torque, reaction force, power, a custom expression):
   compute them in `sandbox.run` from `rows.npz` *(today only if the MuJoCo bindings import there:
   not verified; to add: an expression list on `physics.measure`)*.
7. **Convergence**: the same call with the model's timestep halved and steps doubled.
8. **Sanity**: an analytic sub-case (SymPy in `sandbox.run`) or energy drift.
9. **Plot** with matplotlib in `sandbox.run`; **film** by `frames`, or export caches
   (`export_row`) to `previs.render` or `blender.render`.
10. **Write up**: question, model, answer, checks, limits. (`render-box-engineering-report-with-plots` owns
    the long form.)

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the asked quantity with unit and tolerance; the same answer within 2 percent at half the timestep) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the step of the event; frames 1 to 4) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with single simulation study"}`; `docs_list {q: "what number passes for single simulation study"}`; `docs_list {q: "what should I do first on single simulation study"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/model.xml` · `src/question.md` · `src/analyse.py` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.run {model: "src/model.xml", steps: 5000, measures: ["energy", "penetration", "contacts"], stride: 5, frames: 4}` as saved in the recipe; writes a trace, `report.json` and 4 frames; under a minute.
**Judge.** At the event's step: the quantity from `physics.measure` is inside the brief's tolerance; the half-timestep run differs by under 2 percent; energy drift under 1 percent a second where nothing dissipates. Frames show the event that the number describes. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 primitives and point masses — check: the analytic sub-case agrees within 2 percent · 2 real inertias, contact and friction — check: penetration under 2 mm; half-timestep agreement within 2 percent · 3 joints, limits and actuators — check: 0 limit violations · 4 meshes and disturbances (lookup) — check: the answer moves less than its stated tolerance · 5 film of the event (lookup) — check: the event is visible at the marked frame. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | `physics.measure` has no joint torque, reaction force or custom expression; no second engine for a cross-check | joint limits and penetration measures; grasped object stays in hand; answer unchanged at half the timestep |
| Dexterous hand | core | many small contacts need a 0.5 to 1 ms step; no tactile patch model | fingertip penetration under 1 mm; object does not jitter in grasp; answer unchanged at half the timestep |
| Bimanual and mobile manipulator | core | `physics.measure` has no joint torque, reaction force or custom expression; no second engine for a cross-check | both arms within limits; base does not tip; answer unchanged at half the timestep |
| Wheeled and tracked robot | core | no track or deformable-terrain model | wheel slip and travelled distance against kinematics; answer unchanged at half the timestep |
| Custom mechanism and hardware design | core | no CAD-assembly joints to MJCF; closed loops only as soft equality constraints | range sweep, clearance, loop closure under 1 mm; answer unchanged at half the timestep |
| Humanoid | core | no policy in the loop on GPU | upright measure, foot penetration, joint limits; answer unchanged at half the timestep |
| Quadruped and legged robot | core | no policy in the loop on GPU; no rough-terrain generator | upright measure, foot slip, joint limits; answer unchanged at half the timestep |
| Drone and aerial vehicle | core | no aerodynamics beyond MuJoCo's simple fluid forces | hover thrust equals weight; step response time; answer unchanged at half the timestep |
| Road vehicle and driving | core | no tyre model, no road network | stopping distance against v^2/(2 mu g); no wheel penetration; answer unchanged at half the timestep |
| Boat and underwater vehicle | core | no buoyancy from displaced volume, no waves | neutral buoyancy holds depth; terminal velocity against drag; answer unchanged at half the timestep |
| Rigid bodies and contact | core | `physics.measure` has no joint torque, reaction force or custom expression; no second engine for a cross-check | energy drift, penetration under 2 mm, analytic incline or pendulum case; answer unchanged at half the timestep |
| Articulated objects and furniture | core | no articulated-object source; no URDF input | range sweep with limits measure; opening force at the handle; answer unchanged at half the timestep |
| Soft and continuum robot | core | no volumetric FEM, no pneumatic actuation model | tip position against a beam or constant-curvature formula; answer unchanged at half the timestep |
| Cloth, rope and thin shells | core | no garment-grade cloth solver; rope only as flex or tendon | strain under 10 percent; catenary sag for a hanging rope; answer unchanged at half the timestep |
| Soft bodies and elastic solids | core | no FEM with material models | static deflection against a beam formula; volume kept; answer unchanged at half the timestep |
| Liquids | core | only a block of fluid on a floor; no containers, inflow or rigid coupling | floor leakage and spread measures; dam-break front against the shallow-water speed; answer unchanged at half the timestep |
| Smoke, gas and aerodynamics | core | no gas or aerodynamics operation | drag coefficient of a sphere or cylinder; mass conserved; answer unchanged at half the timestep |
| Granular material and powders | core | no granular material model | angle of repose against the friction angle; answer unchanged at half the timestep |
| Fracture and destruction | core | no fracture operation; pre-fractured rigid pieces in `physics.run` are the only route | piece count and mass conserved; break threshold; answer unchanged at half the timestep |
| Heat and diffusion | core | no heat operation | 1D slab against the analytic erf solution; energy balance; answer unchanged at half the timestep |
| Structures under load | core | no FEM operation | cantilever tip deflection PL^3/(3EI); reactions sum to the load; answer unchanged at half the timestep |
| Molecules and particles | core | see `render-box-chemistry` | energy conservation in NVE; temperature in NVT; answer unchanged at half the timestep |
| Waves, optics and fields | core | no field solver operation | dispersion relation or an analytic mode; answer unchanged at half the timestep |
| Orbits and many-body gravity | core | no n-body operation | energy and angular momentum conserved; Kepler period; answer unchanged at half the timestep |
| Human body and biomechanics | core | no muscle model shipped; no motion-capture fitting in this skill | joint ranges anatomical; ground reaction equals weight at rest; answer unchanged at half the timestep |
| Crowds, traffic and agents | works | social-force agents only; no vehicles or learned behaviour | reached and stuck shares; no agent inside an obstacle; answer unchanged at half the timestep |

## Soft bodies, liquids, granular material, waves and touch

MuJoCo has no garment cloth, liquid or sand: use `cloth.sim`, `particles.cpu`, `waves.solve` and `tactile.patch`; closed-loop CAD, tracks on soil, actuator delay and coupled joints: `assembly.mjcf`, `terrain.track`, `fit.actuator`, `ik.coupled`. How to run and judge each is in `media.md`.

## Add complexity in this order

Point masses and primitives · real inertias · contact and friction · joints and limits · actuators ·
meshes · disturbances · a second engine. Stop at the first level that answers the question.

## Sub-kinds

Statics check (does it hold) · tipping and stability · sliding and friction threshold · drop and
impact · rolling and spinning · mechanism motion (range, clearance, timing) · torque and load
sizing · collision sequence (dominoes, billiards) · settle time · "what if" for a filmed event.

## How it is verified

Half-timestep agreement (required). One of: energy drift under 1 percent a second where nothing
dissipates; an analytic case within tolerance; a second engine *(to add: Drake or Chrono)*; a
filmed reference through `measure.trajectory`. `report.json` stability shows no unstable row.
State plainly what the engine cannot say (MuJoCo: no restitution coefficient, soft contact).

## Benchmarks that exercise this

| Benchmark | Tasks | What its success check measures |
|---|---|---|
| PhySimCode (`physimcode`) | 160600 | re-run the code and compare with the input video |
| Text2Sim (`text2sim`) | 42 | automatic physical and visual scorers plus a blinded user study |
| FEABench (`feabench`) | 15 | target value within tolerance; executability |
| EngDesign (`engdesign`) | 101 | evaluate.py per task with rubrics |
| LLMPhy / TraySim (`llmphy`) | 100 | accuracy of predicted final stable/toppled states |
| SimBench (ChronoBench) (`simbench-chrono`) | not counted | a rule-based judge model calibrated to experts; chronobench/judge.py |
| Frontier-Eng (`frontier-eng`) | 47 | frozen verifiers give a continuous score with hard feasibility limits; Medal Score against frozen baselines |

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: MuJoCo through `physics.run`, `physics.control`, `physics.measure`; `measure.trajectory`;
`cloth.sim`, `particles.cpu`, `waves.solve` and `tactile.patch` (NumPy) for the media MuJoCo lacks;
matplotlib in `sandbox.run`; Rapier and Godot for game-style questions. To add: SymPy mechanics and
PyDy (analytic cases), Pinocchio (inverse dynamics, torques without stepping), Drake (hydroelastic
contact, error-controlled integration), Project Chrono (hard impact, gears, vehicles), Newton
(rigid coupled with cloth, cable or sand), URDF input.

## Not available yet

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

## Vehicles
For a road vehicle, a boat or a drone, `vehicle.run` is the study's simulator: one row is one run, `count` and
`seed` repeat it under gusts or wave phase, and its measures (tracking, lateral acceleration, draft against the
displaced-volume value, heave, tilt, thrust margin) are the numbers the study reports.
