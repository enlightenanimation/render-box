---
name: render-box-demonstration-generation
description: Generate episodes of a task done correctly without teleoperation: training data for an imitation policy, a reference set for a benchmark, test traffic for an evaluation, with observations, actions and simulator states. Use it for "200 successful pick-and-place episodes for this scene". Not for labelled still images, one hand-made trajectory or recording a person.
---

# Demonstration generation

Use it when a person needs episodes of a task done correctly and nobody will teleoperate: training
data for an imitation policy, a reference set for a benchmark, test traffic for an evaluation. The
product is a dataset of successful episodes with observations, actions and simulator states.

Not for: labelled still images (`render-box-synthetic-dataset-with-labels`), one hand-made trajectory (Scripted
controller and trajectory), or recording a person (outside a render call).

## What done looks like

1. The expert's own success rate over the randomised starts, stated (for example 46 of 50 seeds).
2. Only successful episodes kept, each with its seed; the count attempted and kept in the report.
3. Every kept episode **replays to success from its stored state** (lossless: MuJoCo `qpos`, `qvel`,
   `ctrl` per step).
4. Coverage stated in numbers: object pose range (for example x, y within +/- 10 cm, yaw +/- 45
   degrees), not "randomised".
5. Two files: the simulator-side master (robomimic-style HDF5 with states) and the training copy
   (LeRobot format: Parquet plus MP4), with matching frame counts.

## Define the target first

Name the task's success predicate first; an expert without one cannot be filtered. Choose the source:

| Source | When | Cost |
| --- | --- | --- |
| Scripted expert on privileged state (phase waypoints, P-control) | tabletop pick, place, push, open | a page of code per task |
| Planner or IK waypoints | free-space reach and obstacle avoidance | planner in image (another skill) |
| Trained RL policy rollouts | dexterous hands, locomotion | a training run first |
| Expansion of a few source episodes (object-centred segments, transform, replay) | 1 to 10 good episodes exist | segment labels |
| Model-written expert, checked over seeds | many tasks wanted | a loop of write, run, read failures |

Plan 50 to 200 episodes a task for ACT-class policies; MimicGen-style studies use 1,000.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Build and check the scene: `physics.run` with stability measures; the success predicate evaluated
   on a hand-set goal state and on the start state (must be true, then false).
2. Write the expert as a function of privileged state (object and gripper poses) returning `ctrl`.
3. Today: drive it through a `physics.control` session (reset with a seeded `qpos`, hold `ctrl` for
   the control interval, read `obs.json`, frames on) and write episodes with a `sandbox.run` script.
   Slow: one call per control step.
4. To add: a demonstration-generation operation (not built)
   runs the loop inside one job and writes both files plus `report.json`.
5. Replay check: `physics.run` from each episode's start state (a `rows` file), then `physics.measure`
   for penetration and limits; contact events confirm the grasp.
6. Proposed a demonstration-expansion operation (not built) for growth from few sources; each generated episode passes the same replay.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no episode recorder or format writer; `physics.control` drives one world a call | expert success rate stated; every kept episode replays to success from its stored state |
| Bimanual and mobile manipulator | core | no episode recorder or format writer; `physics.control` drives one world a call | expert program passes >= 80% of 50 seeds before data is kept |
| Articulated objects and furniture | core | no episode recorder or format writer; `physics.control` drives one world a call | joint angle reached in every kept episode |
| Dexterous hand | works | no episode recorder or format writer; `physics.control` drives one world a call | kept episodes replay to success; expert success rate stated |
| Wheeled and tracked robot | works | no episode recorder or format writer; `physics.control` drives one world a call | every kept path collision-free by `physics.measure` contacts |
| Humanoid | works | no episode recorder or format writer; `physics.control` drives one world a call | retargeted clip is feasible: no penetration, joint limits respected |
| Quadruped and legged robot | works | no episode recorder or format writer; `physics.control` drives one world a call | no fall in kept episodes |
| Drone and aerial vehicle | works | no episode recorder or format writer; `physics.control` drives one world a call; and no simulator operation for this system (`physics.batch` / `physics.run` (thrust as site actuators; no rotor aerodynamics)) | expert tracking error stated |
| Road vehicle and driving | works | no episode recorder or format writer; `physics.control` drives one world a call | zero-collision episodes only |
| Rigid bodies and contact | works | no episode recorder or format writer; `physics.control` drives one world a call | kept episodes replay bit for bit with `physics.run` |
| Crowds, traffic and agents | works | no episode recorder or format writer; `physics.control` drives one world a call | zero collisions in `crowd.run` measures |

Rare: Custom mechanism and hardware design, Boat and underwater vehicle, Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Granular material and powders, Orbits and many-body gravity, Human body and biomechanics. No fit: Smoke, gas and aerodynamics, Fracture and destruction, Heat and diffusion, Structures under load, Molecules and particles, Waves, optics and fields.

## Add complexity in this order

One fixed start → object pose range → small action noise so the data shows recovery (and the expert
still succeeds) → distractor objects → camera and light variation → more object instances → language
instruction variants.

## Sub-kinds

Scripted phase machines · planner-made · policy rollouts · segment-and-transform expansion · point-cloud
editing without rollouts (DemoGen) · retargeted human motion for humanoids (`motion.retarget`) ·
crowd tracks as demonstrations (`crowd.run`).

## How it is verified

Replay to success; expert success rate; pose-coverage histogram; frame counts equal across files;
a small policy trained on the set beats one trained on a tenth of it (the published pattern: 10 source
demonstrations 11% success, 1,000 generated 91% on one task).

## Benchmarks that exercise this

Meta-World (a scripted policy per task) · ManiSkill 3 (planner solutions, trajectory replay) · MimicGen
and DexMimicGen (method only: code is non-commercial) · RoboTwin 2.0 and its code generator · GenSim,
GenSim2, RoboGen (model-written tasks with oracles) · RoboCasa (generated demonstrations) · Ravens.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

First: Meta-World's policy pattern (MIT), robomimic HDF5 layout (MIT), LeRobot dataset writer
(Apache-2.0), DemoGen (MIT), Minari's DataCollector (MIT). Read for method: RoboTwin 2.0 (MIT, on
SAPIEN), ManiSkill 3 (Apache-2.0). Refused: MimicGen, DexMimicGen (NVIDIA non-commercial licence).
- `demo.generate` makes the demonstrations with no policy file: `expert plan` (a sampling planner on the package's reward terms) or `expert waypoints` (a scripted table of actions with seeded noise); `keep success` keeps only episodes that reach the predicate, and metrics.json states the expert's success rate with its interval.
- `demo.generate` drives `crowd.run`, `vehicle.run`, `orbit.run` and the reduced thermal, pour, scoop, cloth and soft-body models through the same step adapter as `rl.train` (a `render.sim_env.v1` .json); `dataset.render` with `params.env` and a `labels.points` camera draws such a record as points (the adapter puts each state back), and `policy.chunks` clones a picture-and-action-chunk policy from it.

## Not available yet

No operation exists yet for these, which the text marks (not built): a demonstration-generation operation; a
demonstration-expansion operation. Where a step names one, take the route it gives for today, or say the step cannot
be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
