---
name: bimanual-and-mobile-manipulator
title: Bimanual and mobile manipulator
description: Two arms that work on one object, or one or two arms on a base that moves.
aliases: two-arm robot, dual arm manipulation, mobile manipulator, ALOHA style robot, arm on a wheeled base, bimanual handover, two grippers, mobile base with arm, 双臂机器人
---

# Bimanual and mobile manipulator

Two arms that work on one object, or one or two arms on a base that moves.

- **Table-top bimanual**: ALOHA (two 6-axis ViperX followers, 14 actuated values with grippers), two SO-101, two Pandas, OpenArm pairs.
- **Mobile base with one arm**: Stretch (lift and telescoping arm on a differential base), TIAGo, Fetch.
- **Holonomic base with an arm**: TidyBot++ (powered casters, the base modelled as x, y and yaw joints).
- **Mobile bimanual**: Mobile ALOHA, wheeled humanoid torsos (the legged kind is *Humanoid*).

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Table-top bimanual pair | ALOHA, two SO-101, two Pandas | one MJCF with two prefixed arms | upload Menagerie ALOHA > physics.control (4 cameras) | arm separation, 14-value action layout, 50 Hz control | both arms reach a shared point within 1 mm; no arm-to-arm overlap |
| Bimanual with a closed chain | two arms carrying one tray | arms plus weld equality to the object while held | physics.control | equality solref, grip force | internal force stays bounded; object tilt under 2 degrees |
| Lift-and-telescope mobile arm | Stretch | differential base, slide lift, telescoping arm | upload stretch_mujoco or Menagerie > physics.control | lift range about 1.1 m, base speed limits | reaches floor and shelf targets; no tip-over at full extension |
| Holonomic base with an arm | TidyBot++ | base as x, y, yaw joints with velocity actuators | upload > physics.control | base speed 0.5 to 1.0 m/s, arm payload | tracks a 1 m square within 2 cm |
| Mobile bimanual | Mobile ALOHA, wheeled torso with two arms | base plus two arms, 16 to 20 actuated values | compose by attach (robot.describe proposed) | footprint, centre of mass height | tip-over margin with both arms out and payload |
| Arm on a true wheeled base | when wheel slip matters | free body, wheel joints, arm on top | physics.run | wheel friction, base mass | base holds position within 1 cm while the arm moves a payload |

## Representation

MJCF (read today): both arms in one file, the base either as three planar joints (`slide` x, `slide` y, `hinge` yaw) or as real wheels on a free body. URDF and xacro with one macro an arm and a prefix (`left_`, `right_`). SRDF with one planning group an arm plus a combined group. Datasets name the observation and action layout (ALOHA: 14 joint positions, 3 or 4 cameras at 480 x 640).

## Engines

`physics.control` (closed loop, up to 4 cameras a step, which fits ALOHA's camera count) · `physics.run` (reach, tip-over and payload studies) · `physics.batch` (many start states of one handover) · dual-arm reach maps wait for *(proposed)* robot.check (not available yet) (Pinocchio is not listed for `sandbox.run`).

## Parameters

| Parameter | Typical value | Why |
| --- | --- | --- |
| Arm separation | 0.4 to 0.9 m between shoulder axes (not re-read) | shared workspace volume |
| Actuated values | 14 for ALOHA, 13 to 17 for a mobile single arm | action layout of datasets |
| Base model | planar joints with velocity actuators, limit 0.5 to 1.0 m/s and 1 to 2 rad/s (not re-read) | good for manipulation; hides wheel slip |
| Lift range | about 1.1 m on Stretch (from memory) | reach to floor and shelf |
| Base mass and footprint | 20 to 60 kg, 0.34 to 0.6 m wide (from memory) | tip-over margin with the arm out |
| Control rate | 50 Hz policies over a 500 Hz simulation (ALOHA convention, not re-read) | action chunk length |
| Camera set | top, two wrists, front; 480 x 640 | matches what policies were trained on |

## Define the target first

Which arms and base; the shared workspace (a box in metres); the object and whether both arms must hold it at once; the base motion needed (none, planar, true wheels); observations (joint positions, which cameras); the success number (peg inserted 2 cm; cube handed over and lifted 10 cm).

## Build it

- **Known robot**: *(proposed)* robot.fetch (not available yet) (Menagerie holds ALOHA, Stretch 2 and 3, TidyBot, Google Robot); today upload the folder.
- **Two copies of one arm**: *(proposed)* robot.describe (not available yet) attaches the same MJCF twice with prefixes at two mounts (`MjSpec.attach(child, site=..., prefix=...)`, from MuJoCo's own spec-editing skill).
- **Arm on a base**: attach the arm to the base body; choose planar joints unless wheel contact is the question.
- **Task scene**: *Scene and task environment* with the gym-aloha scenes as the reference.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. Two arms are one action vector, the left arm's actuators then the right's. `env.rollout` with `record: states` gives the record the demonstration writers turn into robomimic, LeRobot and RLDS tables.

## Verify

Loads with zero warnings · both arms reach a shared point within 1 mm · no arm-to-arm penetration over the workspace sample (report the minimum distance) · with the arm fully out and the rated payload, the base does not tip (`physics.run`, measure `upright`) · planar base tracks a 1 m square within 2 cm · action and observation vectors have the named layout and length.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Base with a boom: static tip-over payload.

**Operation.** `physics.batch`

**Set-up.** One MJCF: a 20 kg box base 0.34 m wide (centre of mass at its middle, friction 1.0) on a plane, with a rigid boom of 0.001 kg reaching 0.80 m forward of the base centre and a payload sphere at its tip. Rows vary payload mass: 4.0, 5.0, 5.8, 7.0 kg. 3 s.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.002, "integrator": "implicitfast", "rows": 4, "steps": 1500, "measures": ["upright", "displacement"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Tipping payload | 5.397 | kg | rows at 5.0 kg stay upright, rows at 5.8 kg tip | m (r - b) = M b with M 20 kg, b 0.17 m, r 0.80 m |
| Upright at 4.0 and 5.0 kg | 1 | flag | exact | moment balance |
| Tipped at 5.8 and 7.0 kg | 0 | flag | exact | moment balance |

Also check: upright measure a row; tilt angle under 1 degree for the stable rows; the transition lies between 5.0 and 5.8 kg.

## Common failures

Prefix clashes when one model is attached twice · arm-to-arm collision pairs disabled wholesale · a planar base that pushes objects with unlimited force · casters modelled with full friction (the base will not turn) · wrist cameras mounted on the wrong body so they do not follow the gripper.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **ALOHA sim / gym-aloha** (2 tasks: cube transfer, insertion): a staged reward 0 to 4 from contact pairs (touch, lift, transfer or insert); success is the top stage.
- **RoboTwin 2.0** (50): `check_success()` a task class.
- **RoboCasa365** (365): `_check_success` with object and fixture predicates in kitchens; mobile bases.
- **BEHAVIOR-1K** (1016, licence-gated engine): goals over object states (inside, on top, open, filled).
- **Habitat 2.0 rearrangement**: distance-to-goal measures and composite success.
- **MolmoSpaces**: pick, open and navigate tasks judged from MuJoCo state.
What they measure: staged contact events and final object states. Contact-pair names (left gripper, right gripper, object, table) must be stable in the model.

## Toolkits

MuJoCo Menagerie, ALOHA and gym-aloha, stretch_mujoco, TidyBot++, SO-ARM100, OpenArm, RoboTwin 2.0 (watch), robosuite models (watch), Pinocchio, coal, MoveIt 2 (SRDF), LeRobot dataset format.

## Not available yet

Operations this sheet names that Render Box does not have: robot.check, robot.describe, robot.fetch.

## Not verified

Separation, speed, mass and rate values are conventions from memory; none was re-read today. No tip-over case was run.

## Sources

- https://github.com/google-deepmind/mujoco_menagerie
- https://github.com/huggingface/gym-aloha
- https://github.com/hello-robot/stretch_mujoco
- https://github.com/jimmyyhwu/tidybot2

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/scene.xml` · check: `target.json` names the quantity, unit and tolerance, for example both arms place a tray 0.4 m away within 0.01 m · search: "bimanual manipulator", "define the target", "bimanual"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "bimanual manipulator representation", "mobile manipulator"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each arm reaches its keyframe and the base holds still · search: "first test", "dual arm"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `base`, `arms`, `task` · check: `base` writes `src/parts/base.xml` (the mobile base and its wheels); `arms` writes `src/parts/arms.xml` (both arms and grippers); `task` writes `src/parts/task.xml` (the table and tray); each runs alone with trunk's settings and touches nothing else · search: "mount frame", "tray"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "whole body"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of arm PD gain (three values from the model's range), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "arm PD gain"
8. **Verify** · ops `physics.control`, `env.rollout` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "rollout"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "bimanual manipulator for film", "render cache"
### Assemble by merge
Merge base, then arms (mounted on the base), then task. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: the mount frame is the base branch's; an arm's gains are the arms branch's; a shared object pose is the task branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of arm PD gain; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
