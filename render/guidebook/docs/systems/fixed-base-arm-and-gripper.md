---
name: fixed-base-arm-and-gripper
title: Fixed-base arm and gripper
description: A serial chain bolted to a table or a wall, with a tool at the end.
aliases: robot arm, manipulator arm, pick and place, Franka Panda, UR5, parallel gripper, 6-DoF arm, 7-DoF arm, tabletop manipulation, 机械臂
---

# Fixed-base arm and gripper

A serial chain bolted to a table or a wall, with a tool at the end.

- **Six-axis industrial and collaborative arms** (UR5e, UR10e, xArm, Kinova): six revolute joints, position or velocity servo.
- **Seven-axis research arms** (Franka Panda and FR3, KUKA iiwa, OpenArm): one redundant joint, torque sensing.
- **Low-cost hobby arms** (SO-100 and SO-101, Koch, ViperX, WidowX): 5 or 6 hobby servos, large backlash, 0.2 to 0.5 kg payload.
- **SCARA, delta and gantry**: prismatic axes or a parallel linkage (the delta is a closed loop: see *Custom mechanism*).
- **Grippers**: parallel-jaw (Panda hand, Robotiq 2F-85 with its four-bar fingers), suction cup (modelled as a weld or an adhesion actuator), soft fingers.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Six-axis collaborative arm | UR5e, xArm, Kinova on a table | MJCF with position actuators; URDF from the maker | upload Menagerie folder > physics.run or physics.control (robot.fetch proposed) | joint ranges, forcerange, armature 0.1, kp and kv | holds home 5 s, drift under 0.01 rad; reaches 4 poses within 1 mm |
| Seven-axis research arm | Franka Panda or FR3, iiwa, OpenArm | MJCF; 7 hinges, torque or position control | as above | Panda: 87 N m joints 1 to 4, 12 N m joints 5 to 7; damping 1 | rated payload at full reach under 80 percent of forcerange |
| Low-cost hobby arm | SO-100, SO-101, Koch, WidowX | MJCF from the maker's repository; 5 or 6 servos | upload > physics.control | servo kp, backlash (not modelled), payload 0.2 to 0.5 kg | tracks a recorded joint trajectory (physics.fit for damping and armature) |
| Parallel-jaw gripper | Panda hand, Robotiq 2F-85 | slide fingers coupled by tendon or equality; four-bar fingers for the 2F-85 | physics.control grasp | stroke 0.04 m a finger, pad friction, condim 4 or 6, impratio 10 | holds a 0.5 kg box under 1 g and 2 g |
| Suction or magnetic tool | vacuum cup, electromagnet | adhesion actuator or a weld equality switched on | physics.control | adhesion gain, contact patch | holds the rated mass; releases when off |
| SCARA and gantry | pick-and-place cell, 3D printer frame | hinge and slide joints, velocity or position actuators | cad.build > mesh.collision > hand-written MJCF > physics.run | axis travel, speed and acceleration limits | cycle time for a stated move within 5 percent of the profile |
| Arm with a custom tool | welding torch, camera, screwdriver | tool body attached at the flange site | MjSpec attach (robot.describe proposed) | tool mass and offset, tool site | tool point reaches targets within 1 mm; payload margin recomputed |

## Representation

| Form | What it holds | Read today |
| --- | --- | --- |
| MJCF | bodies, joints with `range`, `armature`, `damping`, `frictionloss`; actuators with gains and `forcerange`; tendons and `equality` for coupled fingers; collision geoms apart from visual ones | yes: `physics.run`, `physics.batch`, `physics.control` |
| URDF and xacro | links, joints, limits (`lower`, `upper`, `effort`, `velocity`), inertial, visual and collision meshes; no actuator model, no loops | no operation reads it; yourdfpy, urdfdom and Pinocchio are named as in the image by the `render-box-robotics-export` skill, but `sandbox.run`'s row lists none of them |
| SRDF | planning groups, end effector, disabled collision pairs, named poses | no |
| OpenUSD with UsdPhysics | articulation root, joints, drives, collision approximations | no |
| SDFormat | Gazebo's model form, sensors and plugins inline | no |

## Engines

1. `physics.control`: one arm, closed loop, a call a step; the route for grasps and pick-and-place.
2. `physics.run`: open-loop or constant-control rollouts, up to 256 start states; payload and limit studies.
3. `physics.batch`: thousands of start states on a GPU with MuJoCo Warp; reach and drop sweeps.
4. `sandbox.run` with NumPy and SciPy (its row lists both; Pinocchio and MuJoCo are not listed there): hand kinematics and torque arithmetic; Pinocchio-based checks wait for *(proposed)* robot.check (not available yet).
5. *(proposed)* multibody.run (not available yet) (Chrono) only where a gearbox or belt model is the question.

## Parameters

| Parameter | Typical value | Why |
| --- | --- | --- |
| Joint range | Panda joint 1: -2.8973 to 2.8973 rad; joint 4: -3.0718 to -0.0698 rad (Menagerie `panda.xml`, read 13 Dec) | reach and singular poses |
| Force limit | Panda: 87 N m on joints 1 to 4, 12 N m on 5 to 7 (same file) | payload |
| `armature` | 0.1 kg m2 on the Panda (same file) | reflected rotor inertia; without it the arm is too lively and small steps blow up |
| `damping` | 1 N m s/rad on the Panda (same file) | settles the servo |
| Servo gain | position actuators with kp 2000 to 4500 and matching kv (same file) | tracking error |
| Finger stroke | 0 to 0.04 m a finger on the Panda hand | grasp width up to 0.08 m |
| Fingertip friction | MuJoCo default `friction` is 1 0.005 0.0001 and `condim` 3 (XML reference, read 13 Dec); grasps use `condim` 4 or 6, elliptic cone and `impratio` 10 (harvested MuJoCo skill) | whether a grasp holds |
| Timestep | default 0.002 s (XML reference); `implicitfast` integrator; 0.001 s for stiff grasps | contact stability |
| Payload | 3 kg Panda, 5 kg UR5e, 0.2 to 0.5 kg hobby arm (datasheet figures from memory) | sizing |

## Define the target first

Name the arm or its reach (m), payload (kg), repeatability (mm) and cycle time (s); the tool and what it holds (width, mass, friction); the mount height; the control mode (position, velocity, torque) and rate (Hz); what counts as success (object within 2 cm of the goal with the gripper open).

## Build it

- **A known arm**: *(proposed)* robot.fetch (not available yet) from the Menagerie collection; today, upload the Menagerie folder and step it with `physics.run`.
- **An arm from a URDF**: *(proposed)* robot.convert (not available yet) (MuJoCo's compiler) then *(proposed)* robot.check (not available yet); today nothing converts: `sandbox.run`'s row lists no MuJoCo, so convert outside and upload MJCF.
- **A new arm**: `cad.build` each link (mm), *(proposed)* robot.describe to add joints, mass and limits, `mesh.collision` per link, then `physics.run`.
- **A gripper on an arm**: attach at the flange site with MuJoCo's `attach` (mjSpec) inside *(proposed)* robot.describe (not available yet).

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. An arm with a `joint_position` controller exports as a Gymnasium id as it is; the `mjx` and `isaac-lab` forms take it when the reset draws single joints and has no `reject` rule, and `maniskill` when every object is a primitive.

## Verify

Loads with zero warnings · total mass within 5 percent of the datasheet · holds a pose under gravity for 5 s with joint drift under 0.01 rad (`physics.run`, measures `limits`, `energy`) · reaches four named poses within 1 mm by `physics.control` · holds the rated payload at full reach with peak torque under 80 percent of `forcerange` · self-collision pairs counted and expected ones excluded.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** One-link arm: holding torque, then a rod pendulum.

**Operation.** `physics.run`

**Set-up.** One MJCF: a uniform rod 0.5 m long, 2 kg, on a hinge at one end with a horizontal axis. Run A: a position actuator holds it horizontal for 2 s. Run B: no actuator, no damping, released 5 degrees from hanging.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.001, "integrator": "implicitfast", "joint_damping": 0.0, "armature": 0.0, "actuator_kp_A": 2000, "steps": 3000, "measures": ["energy", "limits", "speed"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Run A holding torque | 4.905 | N m | 1 % | m g L / 2 = 2 x 9.81 x 0.25 |
| Run B period | 1.158 | s | 0.5 % | T = 2 pi sqrt(2 L / (3 g)), small angle |
| Run B energy drift | 0.0 | J | 1e-4 relative over 3 s | conservation |

Also check: actuator force in rows equals the expected torque; period from zero crossings of the joint angle; energy measure stays constant.

## Common failures

Missing armature (jitter, explosions) · visual meshes used for collision (slow, sticky) · inertia from a hollow or non-watertight mesh · gripper fingers that tunnel through thin objects (step too large, no `condim` above 3) · URDF mimic joints dropped by a converter · wrong mesh scale (mm read as m) · effort limits left at zero.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **LIBERO** (130 tasks): pick, place, open, turn on; success is a conjunction of predicates (on, in, open, close) over object states.
- **Meta-World** (50): one arm, one object; success is a distance threshold (for example handle error under 0.03).
- **ManiSkill 3** (80), **robosuite** (13), **robomimic** (5): `evaluate` or `_check_success` a task class (cube height over the table, peg in hole).
- **RLBench** (107): registered conditions (joint, detected, grasped, nothing grasped).
- **CALVIN** (34) and **Franka Kitchen** (7): start and end state compared; a subtask is done when joint or object position is within 0.3 of its goal.
- **Gymnasium-Robotics Fetch**: achieved against desired goal distance under a threshold.
What they measure: object pose or joint state at the end, never trajectory quality. A model for this column must expose object bodies, a gripper site and joint names so these predicates can be written.

## Toolkits

MuJoCo Menagerie, robot_descriptions.py, MuJoCo compiler and mjSpec, yourdfpy, Pinocchio, urdfdom, xacro, SO-ARM100, OpenArm, franka_description, Universal_Robots_ROS2_Description, obj2mjcf, CoACD, coal, MoveIt 2 (SRDF), ros2_control, mujoco_ros2_control.

## Not available yet

Operations this sheet names that Render Box does not have: multibody.run, robot.check, robot.convert, robot.describe, robot.fetch.

## Not verified

Payload and repeatability figures are from memory of datasheets. `sandbox.run`'s row lists no `mujoco`, Pinocchio or trimesh; none was tested.

## Sources

Menagerie `franka_emika_panda/panda.xml` (read with `gh api`, 13 Dec).
- https://github.com/google-deepmind/mujoco_menagerie

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/arm.xml` · check: `target.json` names the quantity, unit and tolerance, for example the gripper places a block within 0.005 m · search: "fixed-base arm", "define the target", "robot arm"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "fixed-base arm representation", "gripper"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the arm holds its keyframe under gravity and the gripper closes on the block · search: "first test", "pick and place"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `arm`, `gripper`, `table` · check: `arm` writes `src/parts/arm.xml` (links, joints and actuators); `gripper` writes `src/parts/gripper.xml` (fingers and pads); `table` writes `src/parts/table.xml` (the table and objects); each runs alone with trunk's settings and touches nothing else · search: "flange", "inverse kinematics"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "grasp"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of pad friction (0.8, 1.0, 1.5), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "pad friction"
8. **Verify** · ops `physics.control`, `env.rollout` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "block"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "fixed-base arm for film", "render cache"
### Assemble by merge
Merge arm, then gripper (mounted on the flange), then table. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: the flange frame is the arm branch's; pad friction the gripper branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of pad friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
