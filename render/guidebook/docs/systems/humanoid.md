---
name: humanoid
title: Humanoid
description: A robot with two legs, a torso and two arms, standing on a floating base: nothing holds the pelvis, so the body moves only through the forces its feet make on the ground.
aliases: humanoid robot, biped robot, two-legged robot, walking robot, Unitree G1, Unitree H1, whole-body control, bipedal locomotion, 人形机器人
---

# Humanoid

A robot with two legs, a torso and two arms, standing on a floating base: nothing holds the pelvis, so the body moves only through the forces its feet make on the ground. Sub-kinds:

- **Full-size or mid-size position-controlled humanoid** (Unitree G1 and H1, Booster T1, Fourier
  N1): 23 to 29 joints, stiff PD on every joint, a learned or model-based walking controller.
- **Small servo humanoid** (Robotis OP3, Berkeley Humanoid Lite, Open Duck): hobby servos, slow
  control rates, large gear friction.
- **Torque-controlled research humanoid** (Talos, Cassie-like bipeds): whole-body inverse dynamics.
- **Humanoid with hands** (H1 or G1 with dexterous hands): loco-manipulation; the hand is the
  `Dexterous hand` column's business.
- **Simulated character** (a human body model): the `Human body and biomechanics` column.

## Sub-kinds

| Sub-kind | Examples | What defines it | Parameters that decide it | Verify by | Toolkits |
|---|---|---|---|---|---|
| Full-size torque humanoid | Unitree H1 and G1, Apollo, Talos, Atlas-class | 19 to 29+ joints, 35 to 90 kg, 1.3 to 1.8 m | timestep 0.002 s; PD at 500 to 1,000 Hz under a 50 Hz policy or QP | falls, speed error, torque share | Menagerie models, Playground, mjlab |
| Small servo humanoid | Booster T1, OP3, Open Duck class | 20 or fewer position servos, 3 to 30 kg | servo kp and speed limit dominate; backlash and delay 10 to 20 ms matter | falls, servo saturation | Booster Gym (Apache-2.0); Open Duck has no licence file |
| Upper body on a fixed or wheeled base | torso with two arms | 14 to 20 arm joints, no balance | as the bimanual column; base as planar joints | tool pose error, clearance | mink, Pinocchio |
| Humanoid with dexterous hands | H2 with hands, G1 with Inspire or Dex3 | adds 12 to 44 finger joints | timestep 0.002 s or less; contact `condim` 4 on pads | grasp held, object pose | mink example with hands |
| Motion-tracking humanoid | a robot that performs a retargeted human clip | reference at 30 to 50 Hz | tracking gains; reference feasibility | per-joint and root error, falls | GMR (BVH path), mjlab tracking, ProtoMotions |
| Character-style torque humanoid | Gymnasium or dm_control humanoid | 17 to 21 torque joints, not a real robot | timestep 0.003 to 0.005 s with frame skip | return only | benchmarks; not for hardware claims |

## Representation

- MJCF (`.xml`) with meshes, from MuJoCo Menagerie: actuator classes already carry kp, damping,
  armature and force ranges. This is the form every physics operation reads.
- URDF for Pinocchio-based tools (Crocoddyl, TSID, PlaCo, Pink); convert once and check masses.
- Reduced models: a linear inverted pendulum (point mass at fixed height), or a centroidal model
  (total momentum plus contact forces).
- Motions: `qpos` at 30 to 50 Hz (NPZ or CSV), a `render.tracks.v1` file for body points, BVH or a
  body-model file as the human source.

## Engines

1. **`physics.control`** (today): one MuJoCo model, stepped under a held `ctrl`, observations back
   each call. The controller runs outside.
2. **`physics.batch` / `physics.run`** (today): fall tests and perturbed starts with fixed controls;
   `upright`, `penetration`, `limits`, `speed`.
3. **`sandbox.run`** (today): `mink` whole-body IK and `pin` (Pinocchio) dynamics in a script.
4. Not there yet: a walking pattern generator (PlaCo, qpmpc), a whole-body controller (TSID),
   predictive control (MuJoCo MPC, Judo), human-to-robot retargeting (GMR), a trained tracking
   policy (mjlab, MuJoCo Playground: the learning lane).

## Parameters

| Parameter | Typical value | Why it decides believability |
| --- | --- | --- |
| Simulation step | 0.002 s (0.001 s for torque control) | Stiff PD and foot contact go unstable above this |
| Control step | 0.02 s (50 Hz policy) or 0.001 to 0.002 s (whole-body QP) | Real robots do not update faster |
| Joint PD | kp 40 to 200 N m/rad legs, kd 1 to 5 N m s/rad; read from the model | Wrong gains give a robot that is too stiff to fall |
| Action scale | 0.5 rad around the default pose | Keeps commands inside reach |
| Armature (reflected rotor inertia) | 0.005 to 0.05 kg m^2; from the model | Without it joints accelerate unrealistically |
| Joint friction loss and damping | 0.1 to 1 N m; 0.5 to 2 N m s/rad | Gear friction dominates small humanoids |
| Foot friction | 0.6 to 1.0, randomised 0.4 to 1.0 | Slipping feet are the first giveaway |
| Contact softness | MuJoCo default `solref` 0.02 s, `solimp` 0.9 to 0.95; stiffer for feet | Soft feet sink and the ZMP plan no longer holds |
| Sensor noise | joint position 0.03 rad, velocity 1.5 rad/s, gyro 0.2 rad/s | A controller tuned without noise fails on hardware |
| Actuation delay | 0 to 0.02 s | Real loops have a step of latency |
| Push test | 3 m/s velocity kick for 0.05 to 0.2 s | Standard robustness probe |
| Pendulum height | measured on the model, 0.6 to 0.9 m | Sets the natural frequency of the walk |
| Step time, length, swing height | 0.4 to 0.8 s, 0.1 to 0.3 m, 0.04 to 0.1 m | Outside these the plan asks for more than the legs can do |

## Define the target first

Write the measurable goal before any model work, for example: "G1 walks 3 m forward at 0.5 m/s on
flat ground, stays upright, feet slide under 0.02 m a step, survives a 1.5 m/s side push", or "the
right hand reaches a pose within 0.01 m while both feet stay planted and the centre of mass stays
over the support polygon". Name the robot model and its source commit, the control rate, the
disturbance, and the pass numbers.

## Build it

- **Standing and reaching**: Menagerie model, keyframe pose, whole-body IK with feet and centre of
  mass as tasks (`mink` in `sandbox.run`), play the joint targets through `physics.control`.
- **Scripted walk**: footsteps, pendulum plan, swing curves, whole-body IK, PD tracking (see the
  skill `scripted-controller-and-trajectory`).
- **Predictive control**: a residual task (upright, height, velocity, effort) for a sampling
  planner; needs control.mpc (not available yet) (proposed).
- **Motion from a human clip**: retarget (GMR, proposed motion.retarget_robot (not available yet)), play
  kinematically to check limits, then track in physics.
- **Trained policy**: the learning lane's route (mjlab, Playground); this sheet's parameters are
  its environment settings.

## Verify

- **Conservation**: with actuators off and no contact, energy drift under 1 % over 2 s (`energy`).
- **Analytic case**: the pendulum's natural frequency, sqrt(g / height), against the sway period of
  the simulated robot; static standing torque against gravity compensation from Pinocchio.
- **Convergence**: rerun at half the timestep; base path differs by less than 0.02 m over 5 s.
- **Real data**: a logged walk of the same robot (joint angles, IMU) compared with
  `measure.trajectory`; cost of transport in the range real robots show (0.3 to 1.5).
- Always: `upright`, `penetration` under 0.01 m, `limits`, no body other than the feet in contact.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Standing weight and free fall.

**Operation.** `physics.control`

**Set-up.** A humanoid MJCF from MuJoCo Menagerie (Unitree G1, BSD-3-Clause) on a plane, its standing keyframe as the start state, position actuators holding the keyframe pose.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.002, "gravity": "0 0 -9.81", "steps": 1000, "ctrl": "keyframe ctrl held"}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| sum of foot normal contact forces after 2 s | total model mass × 9.81 N (mass read from body_mass at steps 0) |  | 2 % | static equilibrium |
| free-fall time from 0.10 m with feet off the ground (second run, root raised 0.10 m) | 0.1428 | s | one timestep (0.002 s) | t = sqrt(2h/g) |

Also check: Number: the two values above inside tolerance; Conservation: during free fall, total energy changes by less than 0.1 %; Convergence: halving timestep to 0.001 s changes the foot force sum by less than 0.5 %.

## Common failures

- Commanding the pelvis pose directly; it is not actuated.
- A plan made on rigid contact, played on soft contact: the robot sinks and tips at step changes.
- Control at the simulation rate (500 Hz policy) that no real robot runs.
- Using a model without armature or friction loss: walks in simulation, shakes on hardware.
- Reference motion with foot sliding or joint-limit violations, blamed on the controller.
- Reading success from a video: a fall half a second after the clip ends is still a fall.

## From human motion to a robot reference

1. **Sources accepted:** `render.motion.v1` on the library skeleton, or BVH.
2. **Retargeter:** General Motion Retargeting (GMR, MIT), **BVH path only**. Its SMPL-X path needs a body model that is not open for commercial use, and the LAFAN1 clips its examples use are CC BY-NC-ND, so neither enters the image; a clip from our own library goes in as BVH.
3. **Output:** a robot `qpos` reference at the clip's frame rate. `mink` (in the image) does the same job per frame when the robot is not in GMR's list.
4. **What it proves:** nothing about feasibility. A kinematic retarget ignores torque limits, balance and foot slip. It is the reference for a tracking controller (trained, or MPC); only a physics rollout that tracks it without falling, with joint torques inside the actuator limits, shows the robot can do it. Until then label the motion "kinematic".

## For film

**Handing a simulated humanoid to a film character.**

*Proposed export form; no operation writes it today.*

- **Motion.** The `qpos` trajectory resampled to a stated frame rate (24, 25, 30 or 60), with the simulation timestep recorded beside it (for example 0.002 s simulated, 30 fps exported, so every 16.67 ms is interpolated: positions linearly, the root and ball-joint quaternions by slerp).
- **Root.** The free joint's position (metres) and quaternion (w, x, y, z as MuJoCo stores it) in world space, Z up.
- **Meshes.** One GLB per body, named as the body is named in the MJCF, in metres, Z up, at the body frame. Visual meshes, not the collision set.
- **Joint map.** One row per joint: name, type, axis in the parent frame, zero pose, parent body, range.
- **Film skeleton map.** A table from robot joints to the library skeleton's joints (pelvis, spine, neck, shoulders, elbows, wrists, hips, knees, ankles). A robot has fewer degrees of freedom than a film rig (a G1 has 29, single-axis each): shoulders and hips are three single-axis joints in series, which are composed into one quaternion per film joint; fingers, toes and spine bends the robot lacks are left at rest and flagged.
- **Export.** BVH, or per-joint quaternions per frame, at 24 or 30 fps, so `motion.retarget` can carry the motion to a film character.
- **Contacts.** Events as time, body, normal force (newtons), from `physics.control`'s contact rows, in the form `foley.events` reads, for footsteps.

## Benchmarks

- **HumanoidBench** (MIT, MuJoCo): locomotion and whole-body manipulation tasks for a Unitree H1; each task has a dense reward from tolerance terms and a success threshold on return.
- **MuJoCo Playground** (Apache-2.0): G1 and other humanoid joystick tasks; no success flag, weighted reward terms, fall termination when the torso up-vector z drops below 0.
- **mjlab** (Apache-2.0): velocity and motion-tracking tasks; termination and reward managers, with tracking metrics and an evaluate script.
- **LocoMuJoCo** (MIT): imitation of reference gaits; tracking reward and trajectory distances (Euclidean, dynamic time warping) on joints and sites.
- **Humanoid tracking for sim-to-real (ASAP, HumanoidVerse, BeyondMimic)** (MIT): tracking error in training, then replay in MuJoCo.
- **ProtoMotions** (Apache-2.0) and **DeepMimic** (MIT): tracking success (no body farther than a threshold from the reference) and mean per-joint error; early termination on a fall.
- **Gymnasium Humanoid** (MIT) and **dm_control** (Apache-2.0): summed reward only; Humanoid-v5 has 17 torque actions in ±0.4.
- **MuJoCo MPC** (Apache-2.0): humanoid stand, walk and track tasks; solved when cost residuals fall under thresholds.
What they measure that our sheet also asks for: falls, speed tracking, reference tracking error. What none measures: foot slip, torque share of limit, push impulse survived.
Not usable: Humanoid-Gym (no licence file), HumEnv (CC BY-NC), PHC (BSD-3-Clause-Clear with SMPL data), Isaac-based suites (engine gated).

## Toolkits

Today: MuJoCo 4.1.0, mink 1.4.0, Pinocchio 4.1.0, coal, qpsolvers with daqp. To add: PlaCo (walk
pattern generator), TSID, qpmpc, MuJoCo MPC or Judo, GMR, Crocoddyl, PyRoki; mjlab and MuJoCo
Playground through the learning lane. Refused: Isaac Lab with Isaac Sim, Isaac Gym projects, PHC
(gated body model and data).

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### meetsitaram/echo (Apache-2.0)

**What it teaches.** Building a humanoid model from a published specification. One source file generates the CAD, the URDF and MJCF, masses, renders and checks; nobody hand-edits a generated file. Check offline before a slow build. Work in rounds: one change, the checks, pictures beside the reference, then write the lesson down.
**Mapping.** A humanoid made with `cad.build` then `physics.run`: one spec, generated models, a check report per round. **Loop position:** define, build, compare.
**Does not transfer.** Fusion-specific build steps.

## Not available yet

Operations this sheet names that Render Box does not have: control.mpc, motion.retarget_robot.

## Not verified

No walk was simulated. Gains and friction values are from MuJoCo Playground's and Quadruped-PyMPC's
source and general practice, not from a Render Box run. PlaCo, TSID and GMR were read (README,
licence, one source file each for PlaCo and GMR) and not installed. Whether GMR's bundled robot
assets all carry open licences was not checked folder by folder.

## Sources

- https://github.com/google-deepmind/mujoco_playground (g1/joystick.py `default_config`)
- https://github.com/Rhoban/placo · https://github.com/stack-of-tasks/tsid · https://github.com/YanjieZe/GMR
- https://www.youtube.com/watch?v=KacvRLnrrIo (pendulum, ZMP, preview control, whole-body IK)
- https://www.youtube.com/watch?v=jnJbXdp2wak (model-based humanoid walking)
- https://github.com/mujocolab/mjlab · https://github.com/google-deepmind/mujoco_menagerie
- https://github.com/meetsitaram/echo (guide read, Apache-2.0)

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A standing task with joint reads, a `height` reward and a `terminate` on height exports to `isaac-lab` (floating base, each torque scaled by its motor's gear), `mjx` and `dm-control`; a walking reward (`velocity`) has a Gymnasium id only.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/robot/model.xml` · check: `target.json` names the quantity, unit and tolerance, for example the robot walks 3 m at 0.5 m/s and survives a 1.5 m/s side push · search: "humanoid", "define the target", "humanoid"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "humanoid representation", "walking"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: standing weight and free fall match the First test above · search: "first test", "push recovery"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `robot`, `terrain`, `controller` · check: `robot` writes `src/robot/model.xml` (the model and its actuators); `terrain` writes `src/parts/terrain.xml` (ground and steps); `controller` writes `src/parts/controller.py` (the plan and PD tracking); each runs alone with trunk's settings and touches nothing else · search: "whole body", "footsteps"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "PD gains"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of foot friction (0.4, 0.7, 1.0), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "foot friction"
8. **Verify** · ops `physics.control`, `measure.trajectory` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "balance"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "humanoid for film", "render cache"
### Assemble by merge
Merge robot, then terrain, then controller: the controller is tuned on the merged model and ground. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: PD gains and armature are the robot branch's (read from the model); footstep timing the controller branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of foot friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
