---
name: dexterous-hand
title: Dexterous hand
description: A multi-finger end effector with 6 to 24 joints, usually on an arm or a floating wrist.
aliases: robot hand, multi-finger hand, in-hand manipulation, Shadow hand, Allegro hand, LEAP hand, finger gaiting, hand retargeting, tendon-driven hand, 灵巧手
---

# Dexterous hand

A multi-finger end effector with 6 to 24 joints, usually on an arm or a floating wrist.

- **Fully actuated research hands**: Allegro (16 joints, 4 fingers), LEAP (16), Shadow (24 joints, 20 actuators).
- **Under-actuated and tendon hands**: Inspire, Ability, ORCA, AmazingHand: 6 to 17 motors drive more joints through tendons or linkages.
- **Human hand models**: MANO-like skeletons (20 to 21 joints) used as a retarget source, not as a robot.
- **Floating hand**: the hand alone on a free or mocap body, for grasp and in-hand tasks without an arm.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Fully actuated 16-joint hand | Allegro, LEAP | MJCF, one position actuator a joint | upload Menagerie folder > physics.control | ranges from the joint map, kp, fingertip friction | each joint reaches both limits; sphere held 5 s |
| Tendon-coupled hand | Shadow (24 joints, 20 actuators) | MJCF with fixed tendons coupling the two outer joints | as above | tendon coefficients, control 0 to 180 degrees for the pair | coupled joints move together within 0.02 rad |
| Under-actuated or linkage hand | Inspire, Ability, ORCA, AmazingHand | mimic joints in URDF; equality or tendons in MJCF | robot.convert proposed (mimic often lost) | coupling ratios, 6 to 17 motors | closing one motor moves all its joints by the stated ratio |
| Floating hand | grasp study without an arm | hand on a mocap or free body | physics.batch over wrist poses | wrist pose set, object mass 0.05 to 0.5 kg | grasp survives gravity reversed |
| Hand on an arm | Shadow on UR10, LEAP on Panda | attached at the flange with a prefix | MjSpec attach (robot.describe proposed) | added mass at the wrist, arm payload margin | arm still holds home with the hand on |
| Teleoperated hand from video | drive the hand from a filmed human hand | 21 landmarks a hand > retarget to joint angles | sandbox.run with MediaPipe hands (bundle in image) > dex-retargeting proposed | landmark smoothing, retarget type (vector, DexPilot) | fingertip position error against landmarks; joints inside limits |
| Tactile fingertip | GelSight or DIGIT pad | touch sensor today; tactile image proposed | physics.control (sensor.tactile proposed) | pad stiffness, resolution | contact disc radius against analytic sphere press |

## Representation

MJCF is the only form that carries tendons, coupled joints and fingertip pads (read today). URDF covers the fully actuated hands (dex-urdf holds about ten); mimic joints stand in for coupling and are often lost in conversion. Retarget configurations are YAML (dex-retargeting). Grasp sets are arrays of wrist pose plus joint angles.

## Engines

`physics.control` (in-hand tasks, a step a call) · `physics.run` (grasp hold and shake tests) · `physics.batch` (thousands of grasp candidates dropped and shaken at once). Many small contacts make hands the slowest robot column: 16 to 24 joints and 20 to 60 active contacts.

## Parameters

Joint ranges (table above) · actuator `kp` 0.4 to 10 N m/rad and `forcerange` 1 to 10 N m on the Shadow (read) · fingertip friction 1.0 to 2.0 with `condim` 4 or 6 (not re-read) · fingertip collision as capsules or 3 to 5 small hulls a pad · `impratio` 10 and elliptic cones for firm grasps (not re-read) · timestep 0.001 to 0.002 s · object mass 0.05 to 0.5 kg.

## Define the target first

Which hand (or joint count and finger count), on an arm or floating; the object set (size 3 to 12 cm, mass); the task (hold, reorient by an angle, open a lid); the success number (object held 5 s under a 5 N disturbance; rotation within 0.2 rad of the goal).

## Build it

- **Known hand**: *(proposed)* robot.fetch (not available yet) (Menagerie: Shadow, Allegro, LEAP, and others); today upload the folder.
- **Hand on an arm**: attach at the flange in *(proposed)* robot.describe (not available yet).
- **Fingertip collision**: `mesh.collision` a link at `max_hulls` 4 to 8, or capsules by hand; *(proposed)* primitives mode.
- **Grasp test**: `physics.batch` rows of wrist poses and joint targets, gravity flipped in a second run.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A hand's finger joints take a `joint_position` controller; a door or a valve is scored by a `joint` atom. `env.rollout` with `record: states` gives the record the demonstration writers turn into robomimic, LeRobot and RLDS tables.

## Verify

Every joint reaches both limits without self-penetration over 1 mm · a 6 cm sphere of 0.1 kg stays in a power grasp for 5 s, then under gravity reversed · contact count and peak penetration reported (`physics.measure`, measures `contacts`, `penetration`) · tendon-coupled joints move together within 0.02 rad.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Two-finger friction pinch: hold or slip.

**Operation.** `physics.run`

**Set-up.** One MJCF: a 0.1 kg box (4 cm cube) between two flat pads on slide joints, each pad pushed by a constant motor force N; friction 1.0 on pads and box, elliptic cone, condim 4. Run A: N = 0.60 N a pad. Run B: N = 0.40 N a pad. Gravity on, 2 s.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.001, "integrator": "implicitfast", "cone": "elliptic", "impratio": 10, "friction": "1.0 0.005 0.0001", "condim": 4, "steps": 2000, "measures": ["displacement", "contacts", "penetration"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Minimum pad force to hold | 0.4905 | N | between runs A and B | N = m g / (2 mu) = 0.1 x 9.81 / 2 |
| Run A box drop | 0.0 | m | under 0.001 m in 2 s (soft-contact creep allowed) | static friction holds |
| Run B box drop | falls |  | over 0.05 m in 2 s | friction limit exceeded |

Also check: box displacement in run A under 1 mm; box displacement in run B over 5 cm; two contacts on the box in run A, penetration under 1 mm.

## Common failures

Mesh fingertips that snag or tunnel · coupled joints modelled as independent · thumb opposition axis wrong after conversion · too few solver iterations so the object creeps · gains copied from an arm (far too stiff for a 30 g finger).

## Hand joint map (names, axes, ranges)

Read from the Menagerie files on 13 Dec 2026 and converted from radians. Finger joints flex about the knuckle's side axis; "abduction" spreads the finger in the palm plane.

| Hand | Joint (name pattern) | Motion | Range, degrees |
| --- | --- | --- | --- |
| Shadow (`rh_`) | `WRJ2`, `WRJ1` | wrist yaw, wrist pitch | -30 to 10; -40 to 28 |
| Shadow | `FFJ4`, `MFJ4`, `RFJ4`, `LFJ4` | finger abduction | -20 to 20 |
| Shadow | `xFJ3` | knuckle flexion | -15 to 90 |
| Shadow | `xFJ2`, `xFJ1` | middle and distal flexion (one tendon, control 0 to 180 for the pair) | 0 to 90 each |
| Shadow | `LFJ5` | little-finger metacarpal | 0 to 45 |
| Shadow | `THJ5`, `THJ4`, `THJ3`, `THJ2`, `THJ1` | thumb base rotation, proximal, hub, middle, distal | -60 to 60; 0 to 70; -12 to 12; -40 to 40; -15 to 90 |
| Allegro | base (`*_0`) | abduction | -26.9 to 26.9 |
| Allegro | proximal, medial, distal | flexion | -11.2 to 92.2; -10.0 to 97.9; -13.0 to 92.7 |
| Allegro | thumb base, proximal, medial, distal | opposition, then flexion | 15.1 to 80.0; -6.0 to 66.6; -10.8 to 94.2; -9.3 to 98.5 |
| LEAP | `*_mcp`, `*_rot`, `*_pip`, `*_dip` | knuckle flexion, abduction, middle, distal | -18.0 to 127.8; -60 to 60; -29.0 to 108.0; -21.0 to 117.0 |
| LEAP | `th_cmc`, `th_axl`, `th_mcp`, `th_ipl` | thumb | -20 to 120; -20 to 120; -26.9 to 140; -76.8 to 107.7 |

For a human-like finger limit set (film use), the Shadow rows are the closest: abduction 20 degrees each way, knuckle -15 to 90, the two outer joints 0 to 90 and coupled.

**Can `video.pose_track` drive a hand retarget?** No. Its row says it reads MediaPipe's 33 body landmarks and the face; fingers are not tracked. A hand retarget (dex-retargeting, MIT) needs 21 landmarks a hand each frame, which MediaPipe's Hand Landmarker gives. The hand bundle is in the image (`sandbox.run`'s row: `/opt/tools/venv` MediaPipe "reads the face, pose and hand bundles in /opt/tools/models"), so a `sandbox.run` bash entry can read hand landmarks today; no operation writes them in a stated form. The piece of work is a `track: hands` option on `video.pose_track` writing 21 points a hand, then *(proposed)* a retarget step; dex-retargeting's vector and DexPilot optimisers take exactly that input.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **Adroit** (4 tasks: door, hammer, pen, relocate): a goal flag a task (door hinge past 1.35 rad, nail depth, pen orientation, ball near target).
- **Gymnasium-Robotics Shadow Hand**: block, egg and pen reorientation; success is goal pose distance under a threshold.
- **IsaacGymEnvs hand tasks** (licence-gated engine): consecutive successes of an object reorientation.
- **MyoSuite** hand tasks: a `solved` term (pose or object within a threshold).
- **RoboPianist** (150 pieces): F1 of pressed keys against the score.
What they measure: object orientation or a joint of the manipulated thing; none checks contact forces. The model must expose the object's free joint and fingertip sites.

## Toolkits

MuJoCo Menagerie (Shadow, Allegro, LEAP), dex-urdf, dex-retargeting, orcahand_description, AmazingHand, MuJoCo tendons and equality, CoACD, obj2mjcf, Taxim and TACTO (touch).

## Not available yet

Operations this sheet names that Render Box does not have: robot.convert, robot.describe, robot.fetch, sensor.tactile.

## Not verified

Friction, `impratio` and timestep values. Hand landmarks through `sandbox.run` were not run. No retarget was run.

## Sources

Menagerie `shadow_hand/right_hand.xml`, `wonik_allegro/right_hand.xml`, `leap_hand/right_hand.xml` (read with `gh api`, 13 Dec).
- https://github.com/google-deepmind/mujoco_menagerie
- https://github.com/dexsuite/dex-urdf
- https://github.com/dexsuite/dex-retargeting

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/hand.xml` · check: `target.json` names the quantity, unit and tolerance, for example the hand rotates a cube 90 degrees within 5 degrees · search: "dexterous hand", "define the target", "dexterous hand"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "dexterous hand representation", "in-hand rotation"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every joint follows the joint map above and fingertips touch without penetration · search: "first test", "finger joints"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `hand`, `object`, `grasp` · check: `hand` writes `src/parts/hand.xml` (the hand model and tendons); `object` writes `src/parts/object.xml` (the object and its friction); `grasp` writes `src/parts/grasp.json` (the grasp keyframes); each runs alone with trunk's settings and touches nothing else · search: "tendon", "grasp"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "fingertip friction"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of fingertip friction (0.8, 1.0, 1.2), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "fingertip friction"
8. **Verify** · ops `physics.measure`, `env.rollout` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "contact"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "dexterous hand for film", "render cache"
### Assemble by merge
Merge hand, then object, then grasp. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: finger joint ranges are the hand branch's (the joint map above); friction the object branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of fingertip friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
