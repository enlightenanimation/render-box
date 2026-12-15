---
name: quadruped-and-legged-robot
title: Quadruped and legged robot
description: A floating-base robot that moves on legs other than a humanoid's two-with-arms layout.
aliases: robot dog, four-legged robot, quadruped locomotion, Unitree Go2, ANYmal, legged robot gait, trot and gallop, hexapod, 四足机器人
---

# Quadruped and legged robot

A floating-base robot that moves on legs other than a humanoid's two-with-arms layout.

- **Twelve-joint quadruped** (Unitree Go1, Go2, B2, Aliengo; Spot; ANYmal; Mini Cheetah): the
  common case. Three joints a leg: hip abduction, hip pitch, knee.
- **Small servo quadruped** (Stanford Pupper, Petoi-class): position servos, 50 to 100 Hz.
- **Biped without arms** (Cassie, Open Duck Mini): legged, not humanoid.
- **Hexapod and other multi-legged walkers**: statically stable gaits.
- **Wheeled-legged robot** (Go2-W, ANYmal on wheels): legs plus driven wheels.
- **Hopper and other single-leg test rigs**: the analytic test case of the family.

## Sub-kinds

| Sub-kind | Examples | What defines it | Parameters that decide it | Verify by | Toolkits |
|---|---|---|---|---|---|
| Mid-size electric quadruped | Go1, Go2, A1, Spot, ANYmal | 12 joints, 12 to 50 kg | timestep 0.004 to 0.005 s, control 0.02 s, kp 20 to 80, kd 0.5 to 2 | speed error, contact pattern, falls | Playground, mjlab, Quadruped-PyMPC |
| Small servo quadruped | hobby and desk robots | 8 to 12 servos, under 3 kg | servo speed limit and delay; friction | gait holds, no stall | MJCF by hand |
| Wheel-legged robot | Go2-W, ANYmal on wheels | 12 leg joints plus 4 wheels | wheel friction and rolling; mode switch | speed, slip, falls | Menagerie where present |
| Quadruped with an arm | Spot with arm, Go2 with arm | 12 + 6 or 7 joints | whole-body IK weights; base as a stabiliser | tool error while standing or walking | mink Spot example |
| Hexapod and many-legged | six or more legs | 18+ joints, statically stable gaits | tripod gait timing; duty factor above 0.5 | stability margin, speed | scripted gaits |
| Biped without arms | Cassie, Digit legs, small bipeds | 10 to 14 joints, some closed chains | `equality` constraints for linkages; springs | falls, speed error | mink Cassie example; Cassie model has no licence file in one lab repository |

## Representation

MJCF from MuJoCo Menagerie (sphere feet, actuator classes with gains); URDF for Pinocchio tools;
a single-rigid-body or centroidal model for predictive control; a gait as frequency, duty factor
and phase offsets for each leg; footholds as a list of positions and times; terrain as a MuJoCo
height field or boxes.

## Engines

1. **`physics.control`** (today): close the loop from outside at the control step.
2. **`physics.batch`** (today): thousands of perturbed starts under fixed controls (drop, shove,
   stand), `upright`, `penetration`, `contacts`.
3. **`sandbox.run`** (today): a scripted gait with analytic leg IK or `mink`, stepping MuJoCo in
   the script.
4. Not there yet: centroidal MPC with a gait scheduler (Quadruped-PyMPC with acados), predictive
   sampling (MuJoCo MPC's quadruped task, Judo), trajectory optimisation under a contact schedule
   (Crocoddyl), trained policies (the learning lane).

## Parameters

| Parameter | Typical value | Note |
| --- | --- | --- |
| Simulation step | 0.004 s with position actuators (Playground Go1), 0.002 s for torque control | |
| Control step | 0.02 s policy; MPC at 30 to 100 Hz with a 500 Hz to 1 kHz joint loop | |
| Joint PD (Go1) | kp 35 N m/rad, kd 0.5 N m s/rad | Playground `default_config` |
| Action scale | 0.5 rad | |
| Torque limit | about 24 N m hip and thigh, 36 N m knee on the 12 to 15 kg class; read from the model | |
| Foot friction | 0.5 in the MPC's cone; randomise 0.3 to 1.2 | |
| Gaits | trot 1.4 Hz duty 0.65; crawl 0.5 Hz duty 0.8; pace 1.4 Hz duty 0.7; bound 1.8 Hz duty 0.65 | Quadruped-PyMPC `config.py` |
| MPC horizon | 12 steps of 0.02 s, first two at 0.01 s | same |
| Swing foot | height 0.05 to 0.1 m; feedback kp 500 N/m, kd 10 N s/m | same |
| Push test | velocity kick up to 3 m/s for 0.05 to 0.2 s, every 1 to 3 s | Playground |
| Sensor noise | joint 0.03 rad, joint velocity 1.5 rad/s, gyro 0.2 rad/s, gravity 0.05 | Playground |
| Mass | 12.7 kg and 15.2 kg small class up to 40 to 127 kg large class | Quadruped-PyMPC robot list |
| Actuator lag | 0.01 to 0.03 s; hobby servos 0.02 to 0.05 s | |

## Define the target first

Examples: "Go2 trots at 0.8 m/s for 10 m on flat ground, speed error under 10 %, body height ripple
under 0.02 m, no foot slip over 0.02 m a stance"; "stands up from lying in 2 s"; "crosses 0.1 m
steps without the body touching". Name gait, speed, terrain, disturbance and pass numbers.

## Build it

- **Scripted gait**: phase clock, stance and swing curves, analytic IK, position targets. First
  rung; no optimiser.
- **Model-based**: gait schedule, centroidal MPC for ground forces, swing controller, joint torques
  by the leg Jacobian transpose or a whole-body QP.
- **Predictive sampling**: residuals for height, orientation, velocity and gait phase.
- **Offline trajectory** (jump, backflip): contact schedule to Crocoddyl, replay with feedback.
- **Trained policy**: learning lane; the table above is its environment configuration.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A `torque` controller with a `velocity`, `up` and `control` reward and a `terminate` on `up` is the walking task; it exports as a Gymnasium id, and a velocity reward has no `mjx` or `isaac-lab` form yet.

## Verify

- **Conservation**: in flight phase (no contact) angular momentum is constant; check on a jump.
- **Analytic case**: a one-leg hopper's apex height from take-off speed; static standing foot
  forces sum to weight and split by the centre-of-mass position.
- **Convergence**: half the timestep, same commands: path differs under 0.02 m over 5 s.
- **Real data**: Froude number and stride frequency in the animal and robot range (trot around
  1.5 to 3 Hz for 10 to 15 kg robots); cost of transport 0.3 to 1.
- Always: measured contact pattern against the gait schedule (`contacts`), `upright`,
  `penetration`, `limits`.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Static stance load share.

**Operation.** `physics.control`

**Set-up.** A quadruped MJCF from MuJoCo Menagerie (Unitree Go1, BSD-3-Clause) on a plane at its home keyframe, position actuators holding it.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.004, "gravity": "0 0 -9.81", "steps": 500, "ctrl": "home keyframe"}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| sum of four foot normal forces | total mass × 9.81 N |  | 2 % | static equilibrium |
| front share of load | (distance from rear feet to centre of mass) / (front-to-rear foot distance), both read from the model |  | 0.03 | moment balance about the rear feet |

Also check: Number: both values inside tolerance; Stillness: trunk speed under 0.005 m/s after 1 s; Convergence: timestep 0.002 s gives the same sum within 0.5 %.

## Common failures

- Feet as boxes or meshes: edge contacts chatter. Use spheres.
- Elliptic friction cone left at default `impratio` 1: feet creep. Menagerie models raise it.
- Swing foot touching down early because servo lag was not modelled.
- A gait tuned at one friction value only.
- MPC model mass or inertia taken from a different robot variant.
- Knees hitting their limits at the commanded body height.

## For film

**Handing a simulated gait to a film creature.**

*Proposed export form; no operation writes it today.*

The film motion library holds **no four-legged clips**, so any film use of a quadruped needs a simulated gait exported like this:
- **Motion.** `qpos` resampled to 24, 25, 30 or 60 fps, with the simulation timestep stated (0.004 s in the Go1 reference; control at 0.02 s).
- **Root.** Trunk position (metres) and quaternion in world space, Z up.
- **Meshes.** One GLB per body named as in the MJCF, metres, Z up, visual meshes.
- **Joint map.** Name, axis, zero pose, parent, range for the 12 joints (hip abduction, hip, knee per leg; leg order as the model names it, FR, FL, RR, RL on Unitree models).
- **Contacts.** Foot touchdown and lift-off as time, foot body, normal force, for `foley.events`; the same rows give the gait diagram used to check the gait is the one asked for.
- **Limits.** A robot dog has three joints per leg and a rigid trunk: no spine flex, no toes, no tail. On an animal rig those stay at rest or are animated by hand; say so in the hand-off.

## Benchmarks

- **MuJoCo Playground** (Apache-2.0): Go1 and other joystick, handstand, getup and recovery tasks; weighted reward terms, fall termination.
- **mjlab** (Apache-2.0): velocity tracking on flat and rough ground; reward and termination managers.
- **legged_gym** and **Unitree RL** (BSD-3-Clause; Isaac Gym, engine gated): velocity-tracking reward terms named in `rewards.scales`; reset on base contact; the deployment check is a MuJoCo replay.
- **Walk These Ways** (MIT, Isaac Gym): a 15-number command (velocity, gait, height, stance) with reward terms; its command set is a good list of what a gait request can ask for.
- **dm_control suite** and **Gymnasium Ant** (Apache-2.0, MIT): summed reward; Ant terminates when torso z leaves 0.2 to 1.0 m.
- **gym-quadruped** (no licence file: study only): a predictive-control test bed without a score.
- **Parkour suites** (CC BY-NC: not usable): distance along a course of gaps and hurdles.
What they measure: speed tracking and falls. What none measures directly: contact pattern against the gait asked for, foot slip, body ripple.

## Toolkits

Today: MuJoCo, mink, Pinocchio, qpsolvers with daqp. To add: Quadruped-PyMPC (with CasADi and
acados), StanfordQuadruped's structure as a skill recipe, MuJoCo MPC or Judo, Crocoddyl, ProxSuite,
OSQP. Reference configs: MuJoCo Playground, Unitree MuJoCo. Refused: legged_gym and
walk-these-ways (Isaac Gym), Isaac Lab tasks; alternative mjlab and Playground.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### uwsbel/sbel-reproducibility (BSD-3-Clause)

**What it teaches.** A trained policy is bound to its contact settings. Their Go2 policy only works with the smooth-contact system, friction 0.9, restitution 0.01, normal stiffness 2e5, damping 60, collision envelope and margin 0.0025 m, 60 solver iterations, and the ground it was trained on.
**Mapping.** Any policy or gait we replay: store timestep, friction, solver settings and ground with it, and refuse a replay on different settings without a warning. **Loop position:** build, verify.
**Does not transfer.** Project Chrono code; the policy weights.

## Not verified

No gait was run. `gym-quadruped`, which Quadruped-PyMPC imports, has no licence file: the route
needs that settled or its environment loop replaced. Torque limits quoted are general figures for
the 12 to 15 kg class, not read from a model file on 13 Dec.

## Sources

- https://github.com/iit-DLSLab/Quadruped-PyMPC (`quadruped_pympc/config.py`)
- https://github.com/google-deepmind/mujoco_playground (go1/joystick.py `default_config`)
- https://github.com/stanfordroboticsclub/StanfordQuadruped
- https://github.com/google-deepmind/mujoco_mpc (`mjpc/tasks/quadruped/quadruped.cc`)
- https://www.reddit.com/r/robotics/comments/1fq45nw/introducing_dialmpc_a_simple_efficient_and_fast/
- https://www.reddit.com/r/ROS/comments/1xdbrnk/i_opensourced_my_quadruped_controller_based_on/
- https://github.com/uwsbel/sbel-reproducibility (guide read, BSD-3-Clause)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/robot/model.xml` · check: `target.json` names the quantity, unit and tolerance, for example the robot trots 2 m at 0.5 m/s without falling · search: "quadruped", "define the target", "quadruped"
2. **Write the smallest model** · ops `physics.batch` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "quadruped representation", "legged robot"
3. **First test on trunk** · ops `physics.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the robot stands from its keyframe and holds under gravity · search: "first test", "trot"
4. **Lay out the parts** · ops `physics.batch` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.batch` · world `world_branch {world_id, name}` per part: `robot`, `terrain`, `gait` · check: `robot` writes `src/robot/model.xml` (the model); `terrain` writes `src/parts/terrain.xml` (ground, slopes and steps); `gait` writes `src/parts/gait.py` (the gait or policy); each runs alone with trunk's settings and touches nothing else · search: "gait", "terrain"
6. **Assemble by merge** · ops `physics.batch` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "foot contact"
7. **Sweep on branches** · ops `physics.batch` · world `world_branch {world_id, name}` per value of terrain friction (0.4, 0.7, 1.0), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "terrain friction"
8. **Verify** · ops `physics.control`, `env.rollout` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "policy"
9. **For film, then tag** · ops `physics.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "quadruped for film", "render cache"
### Assemble by merge
Merge robot, then terrain, then gait. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: the model's gains are the robot branch's; gait timing the gait branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of terrain friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
