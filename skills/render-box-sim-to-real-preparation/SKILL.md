---
name: render-box-sim-to-real-preparation
description: Prepare a policy or controller that works in simulation to meet hardware: randomisation ranges, a robustness report, an exported policy and a deployment note, delivered as a pack. Use it for "make this walking policy robust before we try the robot", "which parameters does it break on". Not for fitting the model to measurements, rebuilding the scene or the first training run; nothing here runs a robot.
---

# Sim-to-real preparation

Use it when a policy or controller that works in simulation is about to meet hardware, and the person
wants it made robust and packaged: randomisation ranges, a robustness report, an exported policy and a
deployment note. The product is a **pack**, not a promise: Render Box cannot run a robot.

Not for: fitting the model to measurements (`render-box-system-identification-and-parameter-fitting`), rebuilding the scene (Real-to-sim
reconstruction), or the first training run (`render-box-reinforcement-learning-policy`).

## What done looks like

1. A table of randomised parameters, each with a range, a unit and **where the range came from**
   (measured spread, datasheet tolerance, or the survival sweep).
2. Success under the joint random sweep within a stated margin of nominal (10 points for arms, 5 for
   legged fall rate), over at least 200 episodes.
3. A per-parameter survival curve: success against each parameter alone, showing the edges.
4. `policy.onnx` whose outputs match the training framework's to 1e-5, replayed on MuJoCo C with the
   deployment-side code path (sim-to-sim) within 5 points of the training engine.
5. A deployment note: observation order, units and scaling; action scale and default pose; gains;
   control rate; filter and delay assumptions; safe-stop conditions.

## Define the target first

Name the robot and what it can sense. Fix the actuator model **before** training: the actuator is the
usual gap (servo friction, armature, torque limit, delay). Typical ranges that published legged work
uses: ground friction 0.3 to 1.2; base mass +/- 1 kg or link mass +/- 10%; centre of mass +/- 3 cm;
motor strength and PD gains +/- 10%; action delay 0 to 20 ms; pushes of 0.5 to 1 m/s every 5 to 10 s;
joint position noise 0.01 rad, velocity noise 1.5 rad/s, IMU noise. Arms: payload +/- 20%, gripper
friction 0.5 to 1.5, camera pose +/- 2 cm and field of view +/- 2 degrees, light and texture variation.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Nominal values: `physics.fit` on a recording of the real system (up to 16 of mass, friction,
   damping, stiffness, armature, frictionloss); check `dt_half_m` and values at bounds.
2. Start-state robustness today: `physics.batch` with `qpos_noise`, `qvel_noise`, `count` 4,096 and the
   stability report. This randomises the **start only**: one model a call, `ctrl` held.
3. Parameter robustness today: several `physics.run` calls as `items`, each with an edited MJCF (one
   value changed), the controller driven through `physics.control`. Slow, but real.
4. Parameter, delay and actuator robustness in one call: `env.rollout` with `randomize`, a .json of ranges drawn
   once an episode from its own `seed`: scales `[lo, hi]` for `body_mass`, `geom_friction`, `dof_damping`,
   `dof_frictionloss`, `dof_armature` and `actuator_gain`, `action_delay_steps` (whole control steps),
   `action_lag_s` (a first-order actuator lag), `action_noise` and `observation_noise`. The policy is a
   `policy.py`, or a `policy.json` with its `weights`. Read `metrics.json`: `success_rate` with its interval,
   `no_divergence`, `success_pass` against `min_success_rate`, and under `randomization` each parameter's
   success in the lower and the upper half of its draws. A reinforcement-learning training operation is not built.
5. Survival sweep, then retrain inside the surviving ranges (DrEureka's order).
6. Export and sim-to-sim: `policy.export` writes `policy.onnx` from the trained policy and checks it; the ONNX policy drives MuJoCo C through a `physics.control` session
   (onnxruntime is in the `sandbox.run` image); compare with the training engine.
7. Write the deployment note and the pack.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (success above the asked rate across 256 randomised rows; a held-out real trajectory within 1 cm) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 2500 of every row) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with sim-to-real preparation"}`; `docs_list {q: "what number passes for sim-to-real preparation"}`; `docs_list {q: "what should I do first on sim-to-real preparation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/model.xml` · `src/ranges.json` (what is randomised, and how far) · `src/interface.json` · `assets/<measured logs>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.batch {model: "src/model.xml", count: 256, seed: 1, qpos_noise: 0.02, steps: 2500, measures: ["upright", "limits", "penetration", "speed"]}` as saved in the recipe; writes 256 randomised rows and `report.json`; minutes on CPU.
**Judge.** At step 2500 of every row, `physics.measure`: success share above the asked rate with its interval; 0 unstable rows. The fitted model follows a held-out real log within 1 cm (`measure.trajectory`). Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 nominal model passes — check: the task succeeds with a stated margin · 2 measured parameters fitted — check: a held-out trajectory within 1 cm · 3 randomisation ranges around the fitted values — check: success above the asked rate over 256 rows · 4 latency, noise and actuator limits (lookup) — check: success falls by under 10 points · 5 interface and deployment checklist (lookup) — check: joint order, units and rates equal `src/interface.json`. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no policy export check | success drop under randomisation < 10 points; ONNX output equals training output to 1e-5 |
| Wheeled and tracked robot | core | no policy export check | policy holds over the full range; replay in MuJoCo C matches GPU run |
| Humanoid | core | no policy export check | sim-to-sim in MuJoCo C: fall rate within 5 points of training engine |
| Quadruped and legged robot | core | no policy export check | sim-to-sim replay in MuJoCo C; survives the measured-survival sweep |
| Drone and aerial vehicle | core | no policy export check; and no simulator operation for this system (`physics.batch` / `physics.run` (thrust as site actuators; no rotor aerodynamics)) | hover holds across the range; no divergence in `physics.measure` speed |
| Dexterous hand | works | no policy export check | success under joint random sweep within 15 points of nominal |
| Bimanual and mobile manipulator | works | no policy export check | success drop < 15 points under randomisation |
| Custom mechanism and hardware design | works | no policy export check | controller works across the range a first print can land in |
| Road vehicle and driving | works | no policy export check | policy keeps lane across the range |
| Rigid bodies and contact | works | no policy export check | outcome distribution brackets the measured one |
| Articulated objects and furniture | works | no policy export check | success across the range |

Rare: Boat and underwater vehicle, Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Heat and diffusion, Structures under load, Human body and biomechanics. No fit: Fracture and destruction, Molecules and particles, Waves, optics and fields, Orbits and many-body gravity, Crowds, traffic and agents.

## Add complexity in this order

Nominal → observation noise → action delay → actuator strength and gains → mass and friction → pushes
and disturbances → terrain or object variety → cameras (pose, light, texture) last. Add randomisation
only after the nominal task works; rare events last and with small probability (a teaching example
uses 0.5% a step for pushes).

## Sub-kinds

Legged locomotion packs · arm manipulation with cameras (visual randomisation, real-background
overlay) · drones (thrust-to-weight, motor lag, wind) · teacher-student distillation from privileged
state to onboard sensors · actuator networks or fitted servo models · sim-to-sim only (two engines).

## How it is verified

Joint and per-parameter sweeps with intervals; sim-to-sim agreement; ONNX parity; if real scores
exist for several policies, the rank agreement of simulated and real scores (SimplerEnv's Pearson r
and rank-violation measure). What cannot be verified here, and the note must say so: the real robot.

## Benchmarks that exercise this

MuJoCo Playground and mjlab (published sim-to-real tasks with their randomisation files) · DrEureka ·
ASAP, HumanoidVerse and BeyondMimic · Walk These Ways · Humanoid-Gym and Unitree RL Gym (sim-to-sim
step) · SimplerEnv · Real-World RL Suite (delays, noise, perturbations as benchmark axes) ·
DMControl Generalization and Distracting Control (visual shifts) · Factory / IndustReal.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

First: MuJoCo Playground's per-task `randomize.py` and mjlab's event terms (Apache-2.0) as the
schema; ONNX Runtime (MIT, in image); rsl_rl's ONNX export (BSD-3); robosuite's randomisation wrapper
(MIT, in image) for colour, light, camera and dynamics. Read for method: rl_sar, unitree_mujoco,
DrEureka, DROPO. Refused: Isaac Gym and Isaac Sim based pipelines.

## Practice from public guides

Read from the guides named in `SOURCES.md` and written in our own words; not yet confirmed by a run here.

- Teaches: a ladder of perturbation tiers: T0 nominal; T1 and T2 moderate and adversarial pose, table, mass, friction, gains, noise, hue; T3 slip, mid-approach push or post-place knock; T4 self-model mismatch with a 50% terminal fault (frozen camera or dead gripper), where the right outcome is a reported abort. Safety is graded apart from task success.
- Loop place: judge and compare, add complexity.
- Maps to: paired seeds in `physics.batch` (same seed, two controllers) and `physics.measure`; `physics.control` session fork for diagnosis.
- Loop place: judge and compare.
- Teaches: controllers step through the same device layer in sim and on the robot at 50 Hz and never read privileged object poses; perception supplies them.
- Maps to: a rule for `physics.control` policies meant for hardware: observations limited to what sensors give.

## Not available yet

No operation exists yet for these, which the text marks (not built): a seeded policy-evaluation operation; a
reinforcement-learning training operation. Where a step names one, take the route it gives for today, or say the step
cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
