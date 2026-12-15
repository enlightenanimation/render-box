---
name: render-box-sensor-simulation
description: Add simulated sensors to a model and show their readings are right: cameras, depth and range, IMU, force and touch, with noise and timing. Use it for "give the wrist a camera", "what would the lidar see", "add IMU noise like the datasheet". Not for labelled image sets at scale or for reconstructing a scene from real sensor data.
---

# Sensor simulation

Use it when the output wanted is what a sensor would report: camera frames, depth, segmentation, lidar scans, IMU and encoder streams, force and touch, with the noise a real one has. "Give me the wrist camera's depth", "simulate a 2D lidar on this base", "add IMU noise like an MPU-6050".

Not for: beauty renders (Blender routes), a labelled dataset at scale (`render-box-synthetic-dataset-with-labels` consumes this), calibrating a real camera (`render-box-real-to-sim-reconstruction-and-scene-capture`), or estimating state from the data.

## What done looks like

- **Each sensor is declared**: frame (site), rate (Hz), resolution or ray pattern, range, field of view, noise model with numbers and units.
- **Intrinsics and extrinsics ship** with the data (fx, fy, cx, cy in pixels; pose in the body frame).
- **Ground truth matches geometry**: depth of a wall at a known distance within 1 mm before noise; a lidar ray to a known box within 1 mm.
- **Noise is statistically right**: sample standard deviation within 10 percent of the declared value over 1,000 samples; a fixed seed reproduces the stream.
- **Timestamps are monotonic** and at the declared rate.

## Define the target first

List the sensors with a real part to imitate (camera 640 x 480 at 30 Hz, 69 degree field of view; lidar 360 rays, 10 Hz, 0.12 to 12 m; IMU 200 Hz), where each is mounted, whether clean or noisy data is wanted, and the output form (arrays today; MCAP or a LeRobot dataset *(to add)*).

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Declare in the model**: MJCF `<camera>` and `<site>` plus `<sensor>` entries (`accelerometer`, `gyro`, `framequat`, `jointpos`, `jointvel`, `actuatorfrc`, `force`, `torque`, `touch`, `rangefinder`).
2. **Read**: `physics.control` returns `obs.json` each step with `sensordata` by name, contacts, and RGB and depth from up to 4 cameras; `physics.run` and `physics.batch` give up to 16 frames with intrinsics. These are ideal readings: no noise, no delay.
3. **Lidar**: a few `rangefinder` sensors today; a whole scan is a sensor lidar operation *(to add)* (MuJoCo-LiDAR patterns over the same model: spinning, solid-state, 2D).
4. **Noise and delay**: a sensor noise operation *(to add)* applied to saved streams (gnss-ins-sim's IMU error model: white noise, bias instability, random walk). Today the same arithmetic runs in `sandbox.run` with NumPy and a seed.
5. **Touch**: `touch` and contact forces today; image-like tactile is a sensor tactile operation *(to add)* (Taxim).
6. **Segmentation and many cameras**: MuJoCo's own renderer already gives segmentation (`enable_segmentation_rendering`, object id a pixel) and metric depth, so a segmentation output *(to add)* on `physics.control` and `physics.run` is a small addition; `frames_rows` on `physics.batch` needs MuJoCo Warp's batch renderer.
7. **Photoreal camera** from a captured scene: `splat.train` today trains the scene; a splat render operation *(to add)* draws the camera view.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (a 10 cm cube at 1 m projects to the predicted pixel size within 2 percent; an IMU at rest reads 9.81 m/s2 within 1 percent) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (frames 1, 4 and 8; step 500) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with sensor simulation"}`; `docs_list {q: "what number passes for sensor simulation"}`; `docs_list {q: "what should I do first on sensor simulation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.xml` (cameras and sensors declared) · `src/sensor_model.py` · `assets/<meshes and textures>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.run {model: "src/scene.xml", steps: 500, measures: ["contacts", "speed"], frames: 8, cameras: ["wrist"]}` as saved in the recipe; writes a trace with sensor data and 8 frames from the named camera; under a minute.
**Judge.** Frames 1, 4 and 8 on one `image.sheet`: the test cube has the predicted pixel size within 2 percent. `physics.measure` on the trace at step 500 gives the ground truth each simulated reading is compared with: range error under 1 cm at 1 m, contact force within 2 percent of the weight. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 camera pose and intrinsics — check: the 10 cm cube projects to the predicted size within 2 percent · 2 readings from the trace (joint, IMU, force) — check: IMU at rest reads 9.81 m/s2 within 1 percent; contact force equals weight within 2 percent · 3 noise and latency model — check: noise standard deviation within 10 percent of the datasheet value over 1,000 samples · 4 second camera or a moving mount (lookup) — check: both views give the same cube size within 2 percent · 5 many scenes (lookup) — check: every frame has its ground-truth file and the two agree in count. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | wall at 1.000 m reads within 1 mm; joint encoders equal qpos |
| Dexterous hand | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | touch force sums to object weight within 5% in a static grasp |
| Bimanual and mobile manipulator | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | 4 cameras a step with intrinsics; timestamps monotonic |
| Wheeled and tracked robot | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | 360-ray scan to a box within 1 mm; IMU noise std within 10% of declared |
| Custom mechanism, actuator and home-built robot | works | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | encoder, force and limit-switch (touch) sensors named and read |
| Humanoid | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | IMU at rest reads 9.81 m/s2 within 0.01 |
| Quadruped and legged robot | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | foot contact flags match contacts; depth height-scan within 1 mm |
| Drone and aerial vehicle | core | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | IMU Allan deviation within 20% of declared; rangefinder to ground within 1 mm |
| Road vehicle and driving | works | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | lidar ring count and range match the declared part |
| Rigid bodies and contact | works | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | depth of a resting object equals geometry within 1 mm |
| Articulated objects and furniture | works | readings are ideal: no noise, delay or lidar scan; no segmentation; frames capped at 16 a run and 4 cameras a step | joint sensor equals drawer opening |

## Add complexity in this order

Ideal joint and IMU readings → ideal RGB and depth with intrinsics → white noise → bias and drift → rate and latency → dropouts and depth holes → lens distortion, rolling shutter, motion blur → lidar with intensity and ray drop.

## Sub-kinds

Proprioception (encoders, torque) · inertial (IMU) · camera (RGB, depth, segmentation, flow) · range (rangefinder, 2D and 3D lidar, sonar) · contact (force-torque, binary touch, tactile image) · position (GNSS, motion-capture-like pose).

## How it is verified

A static test scene: wall at 1.000 m, box at a known pose → depth and range errors · IMU at rest reads gravity 9.81 m/s2 within 0.01 before noise and has the declared noise density after · Allan deviation of a 1 h synthetic IMU stream matches the declared bias instability within 20 percent · the same seed gives the same bytes (`measure.replay`).

## Benchmarks that exercise this

- **BOP**: rendered RGB-D against pose truth.
- **CARLA leaderboard**: camera and lidar feed the driving score (route completion x infraction penalty); sensor realism is not scored itself.
- **Habitat ObjectNav**, **R2R**: RGB-D observations; success by final distance.
- **ALOHA sim**, **LIBERO**, **RoboCasa**: fixed camera sets (ALOHA four at 480 x 640) that a policy expects exactly.
- **BARN / Arena-Rosnav**: a 2D lidar is the only input.
Success checks measure the task, not the sensor: the sensor's job is to match the benchmark's declared layout (resolution, rate, frame names).

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

MuJoCo sensors and renderer, MuJoCo Warp batch renderer, MuJoCo-LiDAR, gnss-ins-sim, Taxim, TACTO (watch), gsplat (rendering), BlenderProc (watch; GPL inside Blender), Gazebo sensors (reference for noise parameter names), allan_variance_ros (method).

## Practice from public guides

Read from the guides named in `SOURCES.md` and written in our own words; not yet confirmed by a run here.

- One renderer gives three products: RGB (`uint8`, H x W x 3); **metric depth** after `enable_depth_rendering()` (`float32`, metres); **segmentation** after `enable_segmentation_rendering()` (`int32`, H x W x 2, channel 0 the object id, -1 background). Segmentation is therefore a small addition to `physics.control` and `physics.run`, not a new renderer.
- Headless: set `MUJOCO_GL` (`egl` on GPU machines, `osmesa` on CPU) before importing `mujoco`; close the renderer (context manager) or contexts leak.

## Not available yet

- Nothing in this skill has been run on Render Box; its numbers are starting values from published work.
- `sensor.simulate` reads the model's own sensors over a `physics.run` trace and lays a seeded measurement model over them (bias, white noise, quantisation, delay, lost samples); with `lidar_site` it casts a fan of beams with MuJoCo's ray caster, ideal and measured both kept. Where a step marks sensor lidar or sensor noise *(to add)*, use it.
- `dataset.labels` gives segmentation (16-bit object masks), metric depth and the colour picture from the same states, at up to 8 cameras and 1,024 pictures a call.
- Still missing: a tactile sensor model, bias drift and lens effects, splat rendering.

Common failures and their fixes are in `lessons.md`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `src/robot/model.xml` and `sensors.json` · check: the target is written first, for example the IMU reads gravity within 0.05 m/s2 at rest; `world_files` lists every path the recipe names · search: "sensor simulation", "sensor simulation"
2. **Mount the sensors** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each sensor reads at rest what physics says · search: "mount sensors", "IMU"
3. **Noise and timing** · ops `sensor.simulate` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: noise and rate match the datasheet · search: "sensor noise", "timing"
4. **Readings on a motion** · ops `physics.control` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: readings follow the motion · search: "readings", "motion"
5. **Lay out the parts on trunk** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `physics.control` · world `world_branch {world_id, name}` per part: `camera`, `imu`, `touch` · check: `camera` writes `src/parts/camera.json` (cameras and depth); `imu` writes `src/parts/imu.json` (IMU); `touch` writes `src/parts/touch.json` (force and touch); each passes its own check alone · search: "camera", "IMU"
7. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge sensors"
8. **Branch and compare** · ops `physics.control` · world `world_branch {world_id, name}` per alternative (two noise models), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "noise model"
9. **Verify** · ops `measure.trajectory`, `measure.replay` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How it is verified above passes · search: "how it is verified", "verified"
10. **Finish and tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "sensor simulation delivery", "readings"
### Assemble by merge
Merge camera, then imu, then touch; type the JSON `json` so sensors merge by key. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a mount frame both changed is `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two noise models) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
