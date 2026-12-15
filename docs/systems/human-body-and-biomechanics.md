---
name: human-body-and-biomechanics
title: Human body and biomechanics
description: The human body as a mechanical system. - **Skeleton as rigid bodies**: segments, joints, masses; driven by joint torques. - **Musculoskeletal model**: the skeleton plus muscle-tendon units that wrap over bone. - **Motion analysis**: measured movement turned into joint angles, joint moments and muscle forces.
aliases: musculoskeletal model, biomechanics simulation, muscle simulation, gait analysis, OpenSim style model, MyoSuite, human joint limits, ergonomics, 生物力学
---

# Human body and biomechanics

The human body as a mechanical system. - **Skeleton as rigid bodies**: segments, joints, masses; driven by joint torques. - **Musculoskeletal model**: the skeleton plus muscle-tendon units that wrap over bone. - **Motion analysis**: measured movement turned into joint angles, joint moments and muscle forces. - **Predictive movement**: a controller or optimiser that produces walking, reaching or grasping. - **Body shape**: a parametric surface by age, height and weight. - **Tissue mechanics**: cartilage, soft tissue, blood flow (finite elements; shared with the continuum columns).

## Sub-kinds

### Whole-body gait

- **Route:** physics.run with a MyoSuite leg or body model.
- **Decides it:** activation patterns or tracked motion, timestep 0.002 s.
- **Check:** ground reaction near body weight in stance; joint angles in limits.

### Arm and hand with muscles

- **Route:** physics.run with MyoSuite arm or hand.
- **Decides it:** activation 0 to 1 per muscle.
- **Check:** static moment against the lever formula.

### Inverse kinematics and dynamics from motion

- **Route:** body.inverse [proposed] with OpenSim as reference.
- **Decides it:** marker or joint positions in m, fps, body mass and height.
- **Check:** marker error under 2 cm; residual forces small.

### Motion from video to loads

- **Route:** video.mocap then body.from_video [proposed].
- **Decides it:** camera count, person height.
- **Check:** scale stated; compared with a force formula, never called a measurement.

### Jump, lift and sport movements

- **Route:** physics.run or sandbox.run point-mass model.
- **Decides it:** take-off speed, mass.
- **Check:** jump height v squared over 2g.

## Representation

- Models: OpenSim `.osim`; MuJoCo MJCF with tendons and muscle actuators (MyoSim); URDF for torque-only bodies.
- Motion: markers `.trc` and C3D; joint angles and forces `.mot` and `.sto`; BVH and FBX on the film side.
- Body surface: MakeHuman parameters (`render.human_cast.v1`), `.glb` with a rig.
- Units: metres, kilograms, newtons, newton-metres, radians in files (degrees only on screen).

## Engines

1. `human.build`: a MakeHuman figure as `.blend` and `.glb`. A film figure: no masses, limits or muscles.
2. `physics.run`, `physics.batch`, `physics.control`: MuJoCo steps any MJCF, including muscle models, though none
   is shipped.
3. `video.pose_track`, `video.mocap`, `motion.retarget`: kinematics from footage for film.
5. Second: Pose2Sim (cameras to OpenSim angles), Anny (open parametric body), MyoConverter.
6. Refused: SMPL family (non-commercial), AddBiomechanics (modified GPL), Hyfydy (proprietary).

## Parameters

| Parameter | Typical value |
| --- | --- |
| Segment mass share of body mass | trunk about 43 %, thigh 14 %, shank 4.5 %, foot 1.4 %, upper arm 2.7 % |
| Walking speed; cadence | 1.2 to 1.4 m/s; about 110 steps a minute |
| Peak vertical ground force, walking; running | 1.1 to 1.2; 2 to 3 body weights |
| Knee flexion in swing | about 60 degrees |
| Muscle specific tension | about 60 N/cm2 |
| Activation, deactivation time | 10 ms, 40 ms |
| Maximum fibre shortening speed | 10 optimal fibre lengths a second |
| Simulation step | 1 to 2 ms |
| Marker filter for gait | low-pass 6 Hz |
| Marker capture; force plate rate | 100 to 200 Hz; 1,000 Hz |

## Define the target first

- a kinematic match (marker RMS error under 2 cm, maximum under 4 cm),
- dynamic consistency (residual forces under 5 percent of peak ground force),
- a task outcome (the hand reaches a point within 1 cm; the body walks 10 m without falling),
- a physiological band (joint moments inside published gait curves; muscle timing consistent with EMG),
- an anthropometric match (height, mass and segment lengths of the person).

## Build it

- **Torque-driven body today**: write or adapt an MJCF humanoid, `physics.run` from standing, read
  `physics.measure` (upright, energy, limits).
- **Muscle-driven body**: bring a MyoSim MJCF as the model input to `physics.run`; muscle `ctrl` is an activation
  between 0 and 1 and is held constant by `physics.run`, so a time-varying pattern needs `physics.control` or a
  `sandbox.run` loop.
- **Inverse analysis** (after OpenSim): scale the model to the person, inverse kinematics on markers, inverse
  dynamics with ground forces, then static optimisation.
- **From video** (after Pose2Sim): calibrate cameras, estimate 2D poses, triangulate, filter, inverse kinematics.
- **Body for a scene**: `human.build`; state that it is a surface with a rig, not a mechanical model.

## Verify

- Conservation and plausibility: total mass and height; joint angles inside anatomical limits; feet do not slide
  in stance; no interpenetration (`physics.measure`).
- Reference cases: standing balance holds for 10 s; passive pendulum swing of the shank has the period its
  inertia predicts; a converted model's moment arms match the source.
- Inverse-analysis thresholds (Hicks et al. 2015): marker errors and residuals as in the target list.
- Real data: joint angles against marker capture where it exists (markerless methods differ by about 3 to 6
  degrees).
- Convergence: halve the step; activation dynamics are stiff and expose a step that is too large.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Static elbow moment holding a weight, and the swing period of a straight leg.

**Operation.** `physics.run`

**Set-up.** Two small MJCF models. A: upper arm fixed, forearm as a 1.5 kg capsule on a hinge with its centre 0.15 m from the elbow, a 5 kg point mass at 0.35 m, a position actuator holding the forearm horizontal. B: a uniform 0.9 m rod on a frictionless hinge at its top, released from 5 degrees.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"gravity_m_s2": 9.81, "timestep_s": 0.002, "duration_s": 5, "note": "physics.run parameter names as its schema gives them; not quoted here"}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| A: elbow moment | 19.37 | N m | 1 % | (5 x 0.35 + 1.5 x 0.15) x 9.81 |
| A: muscle force at a 0.04 m moment arm | 484.4 | N | arithmetic | moment over moment arm |
| B: period | 1.554 | s | 0.5 % | T = 2 pi sqrt(2L/(3g)), small angle |

Also check: Number: moment and period inside tolerance; Shape: A settles with no drift; B amplitude decays by less than 1 % in 5 s with no damping set; Convergence: timestep 0.001 s changes the period by less than 0.1 %.

Note: A rod is not a leg: the test proves the route gives a true number, not that a body model is right.

## Common failures

1. A film rig treated as a mechanical model: no masses, wrong joint centres.
2. Unscaled generic model: moment arms and masses belong to another body.
3. Ground forces not aligned in time or frame with the motion: large residuals.
4. Muscles saturate at 1: the model is too weak for the motion (scale strength with mass and height).
5. Noisy markers differentiated twice: filter before inverse dynamics.
6. Research datasets and body models under non-commercial licences pulled in through a dependency.
7. A learned walking gait that exploits contact softness: check ground force and foot slip.

## Joint limits, joint map and target-motion form

All three parts are recalled or proposed, none verified today.

**Joint limits in degrees** (textbook active ranges for a healthy adult, as taught in goniometry references; individuals vary by 10 to 20 degrees). Usable as `limits` for `motion.retarget` after checking that op's schema.

| Joint | Motion | Low | High |
|---|---|---|---|
| Neck | flexion / extension | -60 | 50 |
| Neck | lateral bend | -45 | 45 |
| Neck | rotation | -80 | 80 |
| Shoulder | flexion / extension | -60 | 180 |
| Shoulder | abduction | 0 | 180 |
| Shoulder | internal / external rotation | -90 | 70 |
| Elbow | flexion | 0 | 150 |
| Forearm | pronation / supination | -80 | 80 |
| Wrist | flexion / extension | -70 | 80 |
| Wrist | radial / ulnar deviation | -20 | 30 |
| Finger MCP | flexion / extension | -30 | 90 |
| Finger PIP | flexion | 0 | 110 |
| Finger DIP | flexion | 0 | 80 |
| Thumb MCP | flexion | 0 | 50 |
| Thumb IP | flexion | 0 | 80 |
| Hip | flexion / extension | -30 | 120 |
| Hip | abduction / adduction | -30 | 45 |
| Hip | rotation | -45 | 45 |
| Knee | flexion | 0 | 135 |
| Ankle | dorsiflexion / plantarflexion | -50 | 20 |

**Map from simulation joints to film skeleton bones.** Simulation names are those of the common OpenSim gait models (also used by MyoSuite legs); film names are the Unreal-style names the `game_engine` rig is believed to use (`human.build` output not inspected today: check one built figure before use).

| Simulation coordinate | Film bone | Axis note |
|---|---|---|
| pelvis_tx, ty, tz, tilt, list, rotation | pelvis | root, six freedoms |
| lumbar_extension, bending, rotation | spine_01 to spine_03 (spread evenly) | three hinges over three bones |
| hip_flexion_r, hip_adduction_r, hip_rotation_r | thigh_r | ball joint as three hinges |
| knee_angle_r | calf_r | one hinge; some models add coupled translation, drop it |
| ankle_angle_r, subtalar_angle_r | foot_r | two hinges |
| mtp_angle_r | ball_r | one hinge |
| arm_flex_r, arm_add_r, arm_rot_r | upperarm_r | clavicle_r stays at rest pose |
| elbow_flex_r | lowerarm_r | one hinge |
| pro_sup_r | lowerarm_r twist | roll about the bone |
| wrist_flex_r, wrist_dev_r | hand_r | two hinges |

Left side by `_l`. Simulation angles are in radians about model axes: convert through world-space bone directions, not by copying angles.

**Target motion accepted by a biomechanics step (proposed for body.inverse (not available yet)).** One NPZ: `fps` (fixed, 30 or more), `joint_names` (list), `positions` [frame, joint, 3] in metres, z up, world frame, `confidence` [frame, joint] optional, `height_m` of the person. Output of `video.mocap` or `video.pose_track` is converted to this form by a small script first; their exact keys were not read. Pose from one camera has no true scale: `height_m` sets it, and the result says so.

## For film

- **Output a film step reads:** physics.run `rows.npz` (joint positions and velocities, contact forces).
- **Units and axes:** radians internally, degrees on screen; N and N m; z up.
- **Time of each saved frame:** saved sample times in seconds.
- **Domain size:** body height in metres as the scale object.
- **Fields worth colouring:** joint moment, muscle activation (0 to 1), contact force. For each, the simulation step writes the global minimum and maximum and the 1 to 99 % range into `film_facts.json` [proposed], with the unit, so the legend is exact.
- **Trajectory export (proposed, one form for all particle systems):** `traj.npz` with `pos` [frame, particle, 3] float32, `t` [frame] seconds, `fps` (fixed), `units`, `box` if periodic, and `unwrapped: true`: positions are unwrapped across periodic boundaries so trails and displacement are right; a wrapped copy is derived, never the reverse.
- **Value image:** beside each colour frame save one float channel from the same camera (EXR, or NPY for 2D frames) holding the raw field value per pixel. Round trip: invert the colour map on the film frame and compare with the value image; pass when the mean error is under 2 % of the fixed range.

## Benchmarks

**MyoSuite and MyoChallenge** (muscle-driven hand, arm and leg; each environment reports `solved` when pose or object is within a threshold), **osim-rl** (Learning to Run, AI for Prosthetics; distance or velocity-matching return on an OpenSim model), **LocoMuJoCo** (tracking reward and trajectory metrics against recorded motion), **Kinesis** (motion-tracking success with muscles), **RoboHive** (`solved` key, includes Myo models). These score control, not measurement accuracy. Requested: a joint-moment accuracy set from public gait data with force plates.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### K-Dense-AI/scientific-agents/scientific-agents/orthopedic-biomechanist/skills/orthopedic-biomechanist/SKILL.md (MIT)

**Teaches what we lack:** quality gates for motion-to-load work.
- Order: marker or pose data, inverse kinematics, then inverse dynamics; check the kinematic fit error before trusting any moment.
- Filter cut-off is stated and the same for positions and forces; mismatched filters create false joint moments at impact.
- Watch for angle-sequence singularities near full extension.
- A musculoskeletal result is a hypothesis until compared with measured moments or muscle activity; reserve actuators and their size are reported.
**Agent loop:** proposed body.inverse (not available yet) after `video.mocap`; gates become its verifier.
**Does not transfer:** implant, tissue and clinical-trial content. Nothing here is medical advice and the skill must say so.

### MyoHub/myosuite/docs (Apache-2.0; docs not re-pulled today)

**Teaches what we lack:** muscles. `human.build` gives a film figure with no actuation.
- Models are MuJoCo files with tendon-and-muscle actuators (elbow, hand, leg, full body); activation in, force out through length and velocity curves.
- Tasks come as environments with a step call and stated observation and reward.
**Agent loop:** load a model in `physics.run`, drive activations from a script, render with physics.render (not available yet).
**Does not transfer:** training baselines need long GPU runs; the speed claim in its paper is unverified by us.

## Not available yet

Operations this sheet names that Render Box does not have: body.from_video, body.inverse, physics.render.

- To add first: MyoSim models and a MyoSuite skill (no new engine), ezc3d, OpenSim for inverse kinematics and
   inverse dynamics (PyPI lists 4.6), a physical export from `human.build`.

## Not verified

- The licence of each file in `opensim-models` (no licence file at the repository root).
- Anny's asset licence beyond the README's statement that it builds on MakeHuman.
- Whether `physics.batch` (MuJoCo Warp) supports muscle actuators and spatial tendons on the GPU.
- MyoSuite's speed claim against OpenSim.

## Sources

https://github.com/MyoHub/myo_sim (README),
https://github.com/MyoHub/myosuite, https://github.com/opensim-org/opensim-core,
https://github.com/perfanalytics/pose2sim (`Pose2Sim/Pose2Sim.py`), https://github.com/naver/anny,
https://github.com/pyomeca/ezc3d, https://www.reddit.com/r/Biomechanics/comments/1sz4dti/ (scaling questions).
- https://github.com/K-Dense-AI/scientific-agents (guide read, MIT)
- https://github.com/MyoHub/myosuite (guide read, Apache-2.0; docs not re-pulled today)

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. Two opposing drives on one joint (a flexor and an extensor) run in the loader and as a Gymnasium id; `isaac-lab` refuses two actuators on one joint by name, and an actuator force read has no `mjx` or `dm-control` form.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/body.xml` · check: `target.json` names the quantity, unit and tolerance, for example the gait replays the clip with joint error under 5 degrees · search: "human body", "define the target", "biomechanics"
2. **Write the smallest model** · ops `human.build` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "human body representation", "human gait"
3. **First test on trunk** · ops `human.build`, `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the body stands in its keyframe within the joint limits above · search: "first test", "joint limits"
4. **Lay out the parts** · ops `human.build` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `human.build`, `physics.run` · world `world_branch {world_id, name}` per part: `body`, `motion`, `ground` · check: `body` writes `src/parts/body.xml` (the skeleton and muscles); `motion` writes `src/parts/motion.json` (the target motion); `ground` writes `src/parts/ground.xml` (floor and contact); each runs alone with trunk's settings and touches nothing else · search: "muscle", "motion capture"
6. **Assemble by merge** · ops `human.build` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "video.pose_track"
7. **Sweep on branches** · ops `human.build`, `physics.run` · world `world_branch {world_id, name}` per value of foot friction (0.6, 0.8, 1.0), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "foot friction"
8. **Verify** · ops `physics.measure`, `motion.retarget` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "retarget"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "human body for film", "render cache"
### Assemble by merge
Merge body, then ground, then motion. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: joint limits are the body branch's (the table above); the target motion the motion branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of foot friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
