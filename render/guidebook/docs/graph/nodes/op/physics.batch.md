# physics.batch

Render Box operation · `op:physics.batch`

Steps many start states (rows) of one MuJoCo model (MJCF .xml) at once on a GPU with MuJoCo Warp (Apache-2.0), every row a world of one batch: for sweeps, fall tests and training data.

- Source: ops.py (OPS['physics.batch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: parallel simulation, physics replicas, physics.batch, 批量物理模拟

## Guidance

Steps many start states (rows) of one MuJoCo model (MJCF .xml) at once on a GPU with MuJoCo Warp (Apache-2.0), every row a world of one batch: for sweeps, fall tests and training data. steps is how many timesteps (the model's own timestep); stride samples every row's state every stride steps (default steps/100). Rows come from a rows .json input, {"rows": [{"id", "qpos", "qvel", "ctrl"}]} (a missing field keeps the start state), or from count rows of the start state (keyframe, default the model's first) with seeded noise (qpos_noise on hinge and slide joints, qvel_noise on every velocity, seed); row 0 has none; ctrl is held for the whole run. At most 65,536 rows and count x steps 40,000,000 a call (about 30 s for a humanoid on a G4). determinism ALL (default) gives the same bits for the same call every time, about 6.7 times slower than NONE. Contact and constraint buffers are sized from the model (a CPU probe, times buffer_margin, default 2) or named (nconmax, njmax a world); a world that overflows them fails the call PHYSICS_OVERFLOW, never a result with dropped contacts. measures: upright (default), displacement (default), energy, penetration, contacts (one event a contact pair begins: time, bodies, force, impulse; at the stride's resolution), of the body named by body (default the first free-jointed one); fallen is a final height under fallen_below metres, or half the start; strain, for a model with flex (cloth, rope: MJCF flexcomp), each edge's length over its rest length (strain_max, strain_final_p95); limits, every limited hinge or slide joint's overshoot past its range (the largest, its joint and time, each joint past limit_tolerance, default 0.01 rad or m); speed, the largest |qvel| and exploded (not finite, or past explode_above, default 100). report.json's stability judges every row: unstable when it diverged, exploded, went past a joint limit, sank a contact past penetration_tolerance (default 0.02 m) or, with strain measured, stretched a flex edge more than 10 % past its rest length, with the stable count and each unstable row's reasons; a robotics scene check asks for penetration, energy, limits and speed. frames (1 to 16) renders that many samples, evenly spaced, of row frame_row (default 0) from cameras (the model's cameras by name, default all, at most 4; the free camera for a model with none) at frame_size [width, height] (default 320x240, at most 1280x1024) with MuJoCo's own renderer, offscreen through EGL (frame_renderer filament draws the RGB with MuJoCo's physically based Filament renderer on Vulkan in software instead, the depth still EGL's; its first frame compiles shaders, about 1 s): out/frames/<camera>.png (the frames side by side, four to a row), out/frames/frames.npz (each camera's rgb and depth in metres) and out/frames/frames.json (each camera's field of view, focal length in pixels and pose at every frame). export_row (a row index) writes that row as caches previs and matte load: out/cache/<flex>.obj and <flex>.pc2 (Blender's Mesh Cache PC2, every sample) for each flex, and out/cache/tracks.json (render.tracks.v1) of the free bodies. Writes out/rows.npz (row_id, t, qpos and qvel as [row, sample, coordinate], final_qpos, final_qvel, diverged), out/measures.json and out/report.json (buffers, device, versions, state_hash, output_hash, cache). The first call of a model's structure on a GPU compiles its kernels (16 to 90 s) and writes out/kernel_cache.tar: keep it and name it as kernel_cache next time (report.json's cache.key says what it is for: the model's structure, the GPU, the versions and the determinism mode; a mass or size change keeps it, an added body does not), and the call starts in under a second. physics.run steps the same rows on CPU. A policy in the loop: policy (a policy.json of kind mlp or linear, tanh, obs [qpos, qvel], act_dim the model's actuators) with weights (its weights.npz, W0 b0 ...) sets every row's ctrl from every row's state each act_every steps (default 1), so many rollouts of one policy run at once; physics.run steps the same policy row by row on CPU. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for many MuJoCo start states at once on a GPU. Not for stepwise control: use physics.control.

## Choice

- Best for: many MuJoCo start states at once on a GPU
- Not for: stepwise control
- Instead: `physics.control`
- Costs: cpu on g4, l4, start 45.0 s, 3.4 s per call (estimate), 6.0 GiB VRAM
- Limits: At most 65,536 rows and count x steps 40,000,000 a call (about 30 s for a humanoid on a G4); frames (1 to 16) renders that many samples, evenly spaced, of row frame_row (default 0) from cameras (the model's cameras by name, default a; the free camera for a model with none) at frame_size [width, height] (default 320x240, at most 1280x1024) with MuJoCo's own renderer, offscr; wall 900 s
- Evidence (best_for, row): ops.py OPS['physics.batch'] guidance
- Evidence (costs, estimate): estimate from a G4 measurement of the same steps, 8 Dec 2026: MuJoCo Warp 4.1 in deterministic mode, 1,024 humanoid rows x 1,000 steps in 3.1 to 3.4 s in proces
- Evidence (limits, row): ops.py OPS['physics.batch'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.control'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.batch: writes out/measures.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row physics.batch: its guidance names Blender
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.batch: its guidance names mujoco

## Linked from

- [Size static contact buffers for batched MuJoCo GPU rollouts](../method/size-static-contact-buffers-for-batched-mujoco-gpu-rollouts.md) (`method:size-static-contact-buffers-for-batched-mujoco-gpu-rollouts`) uses this
- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-failure-and-stress-test](../skill/render-box-failure-and-stress-test.md) (`skill:render-box-failure-and-stress-test`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Marble run and ball course](../style/abstract-3d-motion-design--marble-run-and-ball-course.md) (`style:abstract-3d-motion-design/marble-run-and-ball-course`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this
- [Granular material and powders](../system/granular-material-and-powders.md) (`system:granular-material-and-powders`) uses this
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Quadruped and legged robot](../system/quadruped-and-legged-robot.md) (`system:quadruped-and-legged-robot`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this
- [Soft and continuum robot](../system/soft-and-continuum-robot.md) (`system:soft-and-continuum-robot`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo Warp world allocation and overflows](https://mujoco.readthedocs.io/en/stable/mjwarp/index.html) · Reviewed 2026-12-12 · physics.batch runs multiple starts of one model. The worker passes nconmax and njmax to put_data. Check buffer_margin, determinism, steps and stride when comparing starts.
  **Limit** · The hosted GPU worker sizes buffers from per-world values. The upstream API pools contact capacity across worlds and limits constraints per world. The worker refuses results on detected overflow.
