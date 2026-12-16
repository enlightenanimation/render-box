---
name: render-box-hardware-design-check
description: Check a hardware design in simulation before it is built: range and clearance, holding and peak actuator effort, duty cycle, load cases, with a margin for each requirement. Use it for "can these motors lift it", "does the linkage clear the frame". Not for making the model, structural stress, or a search over many designs.
---

# Hardware design check

Use it when a design decision waits on a number from simulation: "is this servo enough for the elbow", "will the lid clear the frame", "does it tip with the arm out", "what ratio do I need", "does the gripper hold 500 g". The product is a short verdict with numbers, margins and the runs behind them.

Not for: stress in a part (*Structures under load*), heat (*Heat and diffusion*), finding the best design over many variables (`render-box-parameter-sweep-robustness-and-design-optimisation` takes over once the check exists), or making the model (`render-box-robot-or-mechanism-model`).

## What done looks like

- **Each requirement has a number, a limit and a margin**: peak torque 2.1 N m against 3.0 N m rated, margin 30 percent.
- **Load cases are named**: worst pose, worst payload, worst acceleration, and for a base the worst slope.
- **A hand calculation agrees** with the simulation within 10 percent for at least one case (static torque = m g r).
- **Collisions and clearance** over the full range: minimum distance and where it occurs.
- **Sensitivity**: the verdict holds with mass and friction 20 percent worse.

## Define the target first

Requirements as numbers (payload kg, reach m, speed, cycle time, slope); the candidate parts (motor stall torque and no-load speed, ratio, battery voltage); the duty; safety factor (1.5 to 2 on torque is common practice); which checks apply: torque and speed, range and clearance, tip-over, grip, drop.

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Model**: from `render-box-robot-or-mechanism-model` (`cad.build`, `mesh.collision`, hand-written or a robot describe operation *(to add)* MJCF).
2. **Static torque**: `physics.run` holding each worst pose with position actuators; read actuator force from rows (measure `limits` flags saturation). Compare with m g r in `sandbox.run`.
3. **Dynamic torque and speed**: `physics.run` or `physics.control` along the required motion in the required time; peak and RMS torque and speed a joint; plot against the motor's torque-speed line in `sandbox.run`.
4. **Range and clearance**: sweep in `physics.batch` rows: rest, each joint alone at lower, middle and upper limit, then 8 seeded whole-body combinations; fail any moved pose with overlap over 2 mm (rule set from the harvested 3dcodeverse joint skill); measures `penetration`, `contacts`. Minimum distance (not only contact) is *(to add)* in a mech check operation *(to add)* through coal.
5. **Tip-over and slope**: `physics.batch` rows over payload and tilt; measure `upright`.
6. **Grip and drop**: `physics.run` with the object in the gripper under 1 g and 2 g; drop from the stated height.
7. **Sensitivity**: repeat with mass, friction and damping varied 20 percent (`physics.batch` rows).
8. **Verdict**: a mech check operation *(to add)* collects the table; today `sandbox.run` writes it and `typst.compile` prints it.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (peak actuator effort under the limit with a factor of 1.5; zero interference over the full range; holds payload at full reach) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 2500 of every row) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with hardware design check"}`; `docs_list {q: "what number passes for hardware design check"}`; `docs_list {q: "what should I do first on hardware design check"}`.
**Clearance and motors.** `measure.mechanism {model, limits, rows}` takes a physics.run or physics.control `rows.npz` and a limits file: the least distance between named geoms or bodies, and each motor's inverse-dynamics load through its ratio and efficiency against its stall-torque to no-load-speed line and continuous rating.

**Sources.** `world.render.json` · `src/look.md` · `src/design.xml` · `src/parts/<part>.py` · `src/requirements.json` · `assets/<supplied CAD>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.batch {model: "src/design.xml", count: 64, seed: 1, qpos_noise: 0.02, steps: 2500, measures: ["limits", "penetration", "energy", "upright"]}` as saved in the recipe; writes 64 rows of traces and `report.json`; a few minutes on CPU.
**Judge.** At step 2500 of every row, `physics.measure`: 0 limit violations, penetration under 1 mm, 0 unstable rows. The margin of each requirement in `src/requirements.json` is positive in 64 of 64 rows; the worst row is named. Look at frames of the worst row. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 kinematics only — check: full range sweep with 0 interference and stated clearance · 2 masses and payload — check: static holding effort under 50 percent of each actuator's limit · 3 dynamics of the duty cycle — check: peak effort and speed inside limits with a factor of 1.5 · 4 load cases and disturbances (lookup) — check: 64 of 64 rows pass; the worst row and its margin are named · 5 design change loop (lookup) — check: after each change `cad.build` size and volume checks pass and rungs 1 to 3 hold. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | peak torque <= 80% of limit at rated payload and full reach; hand value m g r within 10% |
| Dexterous hand | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | fingertip force >= 2x object weight / friction; no self-collision in range |
| Bimanual and mobile manipulator | core | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | no tip-over with arm out and payload; shared workspace volume reported |
| Wheeled and tracked robot | core | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | climbs target slope; wheel torque <= 80% rated; stops within stated distance |
| Custom mechanism, actuator and home-built robot | core | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | every requirement has number, limit, margin; verdict holds at +-20% mass and friction |
| Humanoid | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | joint torque and speed within limits over a reference gait |
| Quadruped and legged robot | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | peak knee torque within limit in a trot and a 0.3 m drop |
| Drone and aerial vehicle | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | thrust to weight >= 2; hover time from battery energy |
| Road vehicle and driving | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | gradeability and braking distance against the requirement |
| Rigid bodies and contact | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | enclosure does not tip at 10 deg; survives a 0.5 m drop without parts separating |
| Articulated objects and furniture | works | no minimum-distance measure, no motor-curve check, no gearbox or belt model, no single verdict report | lid opens with <= stated force; gas strut holds |

## Add complexity in this order

Hand calculation → static hold → motion with ideal actuators → force and speed limits on → armature and friction → backlash or compliance (a multibody run operation *(to add)*) → sensitivity → optimisation.

## Sub-kinds

Actuator sizing · range of motion and clearance · stability and tip-over · grip and payload · drop and impact survival (rigid only) · linkage synthesis a mech linkage operation *(to add)* · thermal and structural (other rows).

## How it is verified

The hand calculation case · energy balance of the run (measure `energy`: no gain without actuation) · step halved: peak torque changes under 5 percent · the same model reproduces a textbook mechanism number (pendulum period, four-bar coupler point) within 1 percent.

## Benchmarks that exercise this

- **BuildArena** (9): transport distance, supported load, lift height.
- **BesiegeField**: distance or throw range.
- **CADAgentBench** (200): geometry at true scale and unseen load checks.
- **Eureka** and **Language to Rewards**: not design checks, but the same loop (a model proposes, simulation scores).
Success checks measure one functional number after simulation, with hidden load cases. None covers actuator sizing or clearance sweeps; our torque-margin and 2 mm sweep rules have no public benchmark (request filed).

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

MuJoCo (actuator force and limits), Pinocchio (inverse dynamics without stepping), coal (distances), pylinkage, PyDy and SymPy mechanics, bd_warehouse (real part sizes), build123d, Project Chrono (gears, belts, tracks), FMPy (motor and drive models as FMUs), PythonRobotics (reference arithmetic).

## Not available yet

- Nothing in this skill has been run on Render Box; its numbers are starting values from published work.
- Operations the steps mark *(to add)* do not exist: robot describe, mech check, multibody run, mech linkage. Until they do, follow the "Today" route of each step.

Common failures and their fixes are in `lessons.md`.
