---
name: render-box-teleoperation-and-demonstration-data
description: Generate episodes of a task done correctly without teleoperation: training data for an imitation policy, a reference set for a benchmark, test traffic for an evaluation, with observations, actions and simulator states. Use it for "200 successful pick-and-place episodes for this scene". Not for labelled still images, one hand-made trajectory or recording a person.
---

# Teleoperation and demonstration data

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
   (LeRobot format: Parquet, written with pyarrow, plus MP4), with matching frame counts.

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

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (every kept episode ends with the success predicate true and replays within 1 cm; frame and action counts agree) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the first and the last step of every episode) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with teleoperation and demonstration data"}`; `docs_list {q: "what number passes for teleoperation and demonstration data"}`; `docs_list {q: "what should I do first on teleoperation and demonstration data"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.xml` · `src/task.json` · `src/expert.py` · `src/write_episodes.py`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.control {model: "src/scene.xml", reset: true, steps: 20, frames: 2}` as saved in the recipe; writes one control interval a call, driven by `src/expert.py`; states and frames; slow, one call a step.
**Judge.** For each of 10 episodes: predicate false at step 1 and true at the last step; replay from the stored start state, then `physics.measure`: penetration under 2 mm, 0 limit violations, object within 1 cm of the recorded end. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 one scripted episode — check: predicate false at the start, true at the end · 2 10 seeded episodes — check: 10 of 10 replay within 1 cm · 3 varied starts and objects — check: success share stated; failed episodes kept out, each with its reason · 4 camera observations and a dataset format (lookup) — check: every episode loads; frame and action counts agree · 5 human teleoperation input or growth from few demonstrations (lookup) — check: each new episode passes the same replay. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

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
- `demo.generate` writes scripted-expert episodes in the same record form as `env.rollout`; `log.write` logs a record as MCAP or HDF5 and `dataset.read` reads LeRobot, robomimic, Minari or D4RL demonstrations back into it.

## Practice from public guides

Read from the guides named in `SOURCES.md` and written in our own words; not yet confirmed by a run here.

- Teaches: checks with thresholds: idle head over 1 s or over 10% of the episode gives a policy that never starts; timestamp gaps over 2 periods, jitter over 0.1 (std over mean), sample-rate mismatch over 10%; action-state lag gives late grasps. Set the true fps before any check (30 on a 10 Hz set breaks every threshold). Work on a copy, never filter in place; a null score means needs review.
- Maps to: `measure.trajectory` on each generated episode before it is kept.
- Teaches: every feature needs dtype and shape; offsets are multiples of 1/fps and padded frames carry an `_is_pad` flag; do not trust video readiness from an import; inspect before any edit; statistics are a write step of their own.
- Loop place: write source.
- Teaches: name source format, target version, roots and modalities first; one route per source; RLDS import and RLDS export are different routes; version migration is not a format conversion; never write into the source tree; no upload unless asked.
- Loop place: look up, write source.

## Not available yet

No operation exists yet for these, which the text marks (not built): a demonstration-generation operation; a
demonstration-expansion operation. Where a step names one, take the route it gives for today, or say the step cannot
be done yet.

Recording and writing are built: run the expert as your own `policy.py` with `env.rollout` and
`record: states`, then `render env episodes <package> --record rollouts.npz --to robomimic` (or `lerobot`, `d4rl`,
`minari`, `rlds`) writes the episode files, successes only unless `--all`; camera frames are not written.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
