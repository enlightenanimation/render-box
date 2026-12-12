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

Steps many start states (rows) of one MuJoCo model (MJCF .xml) at once on a GPU with MuJoCo Warp (Apache-2.0), every row a world of one batch: for sweeps, fall tests and training data. steps is how many timesteps (the model's own timestep); stride samples every row's state every stride steps (default steps/100). Rows come from a rows .json input, {"rows": [{"id", "qpos", "qvel", "ctrl"}]} (a missing field keeps the start state), or from count rows of the start state (keyframe, default the model's first) with seeded noise (qpos_noise on hinge and slide joints, qvel_noise on every velocity, seed); row 0 has none; ctrl is held for the whole run. At most 65,536 rows and count x steps 40,000,000 a call (about 30 s for a humanoid on a G4). determinism ALL (default) gives the same bits for the same call every time, about 6.7 times slower than NONE. Contact and constraint buffers are sized from the model (a CPU probe, times buffer_margin, default 2) or named (nconmax, njmax a world); a world that overflows them fails the call PHYSICS_OVERFLOW, never a result with dropped contacts. measures: upright (default), displacement (default), energy, penetration, contacts (one event a contact pair begins: time, bodies, force, impulse; at the stride's resolution), of the body named by body (default the first free-jointed one); fallen is a final height under fallen_below metres, or half the start; strain, for a model with flex (cloth, rope: MJCF flexcomp), each edge's length over its rest length (strain_max, strain_final_p95); limits, every limited hinge or slide joint's overshoot past its range (the largest, its joint and time, each joint past limit_tolerance, default 0.01 rad or m); speed, the largest |qvel| and exploded (not finite, or past explode_above, default 100). report.json's stability judges every row: unstable when it diverged, exploded, went past a joint limit, or sank a contact past penetration_tolerance (default 0.02 m), with the stable count and each unstable row's reasons; a robotics scene check asks for penetration, energy, limits and speed. frames (1 to 16) renders that many samples, evenly spaced, of row frame_row (default 0) from cameras (the model's cameras by name, default all, at most 4; the free camera for a model with none) at frame_size [width, height] (default 320x240, at most 1280x1024) with MuJoCo's own renderer, offscreen through EGL (frame_renderer filament draws the RGB with MuJoCo's physically based Filament renderer on Vulkan in software instead, the depth still EGL's; its first frame compiles shaders, about 1 s): out/frames/<camera>.png (the frames side by side, four to a row), out/frames/frames.npz (each camera's rgb and depth in metres) and out/frames/frames.json (each camera's field of view, focal length in pixels and pose at every frame). export_row (a row index) writes that row as caches previs and matte load: out/cache/<flex>.obj and <flex>.pc2 (Blender's Mesh Cache PC2, every sample) for each flex, and out/cache/tracks.json (render.tracks.v1) of the free bodies. Writes out/rows.npz (row_id, t, qpos and qvel as [row, sample, coordinate], final_qpos, final_qvel, diverged), out/measures.json and out/report.json (buffers, device, versions, state_hash, output_hash, cache). The first call of a model's structure on a GPU compiles its kernels (16 to 90 s) and writes out/kernel_cache.tar: keep it and name it as kernel_cache next time (report.json's cache.key says what it is for: the model's structure, the GPU, the versions and the determinism mode; a mass or size change keeps it, an added body does not), and the call starts in under a second. physics.run steps the same rows on CPU. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.batch: writes out/measures.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row physics.batch: its guidance names Blender
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.batch: its guidance names mujoco

## Linked from

- [Size static contact buffers for batched MuJoCo GPU rollouts](../method/size-static-contact-buffers-for-batched-mujoco-gpu-rollouts.md) (`method:size-static-contact-buffers-for-batched-mujoco-gpu-rollouts`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo Warp world allocation and overflows](https://mujoco.readthedocs.io/en/stable/mjwarp/index.html) · Reviewed 2026-12-12 · physics.batch runs multiple starts of one model. The worker passes nconmax and njmax to put_data. Check buffer_margin, determinism, steps and stride when comparing starts.
  **Limit** · The hosted GPU worker sizes buffers from per-world values. The upstream API pools contact capacity across worlds and limits constraints per world. The worker refuses results on detected overflow.
