# physics.control

Render Box operation · `op:physics.control`

Drives one MuJoCo model (MJCF .xml, with its meshes as further inputs) step by step with MuJoCo C (Apache-2.0), for a controller, a policy or an agent that acts on what it sees.

- Source: ops.py (OPS['physics.control'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: controller rollout, physics.control, simulate a controller, 控制器仿真

## Guidance

Drives one MuJoCo model (MJCF .xml, with its meshes as further inputs) step by step with MuJoCo C (Apache-2.0), for a controller, a policy or an agent that acts on what it sees. A call may reset (reset true, or keyframe), set qpos and qvel, holds ctrl (one number an actuator) for steps steps (default 1, 0 only observes), and writes out/obs.json: time, qpos, qvel, act, ctrl, sensordata by sensor name, contacts (geoms, distance, normal force), the largest velocity over the steps, MuJoCo's warnings and diverged (an unstable or non-finite state, after which the next call starts from the model's initial state); frames true renders the state after the steps from cameras (the model's own, by name, or free; at most 4) at frame_size into out/frames/ (RGB and depth, as physics.run's verification frames). For many calls, open a session of this op (op_family physics.control): it keeps the model compiled and its state between calls, so each call continues where the last one ended while it names the same model files, and starts again when they change or reset is true. Every answer carries the whole state and names it (from_state, state), so any call can be repeated from it; close the session when done, since it holds a machine. A session that declares limits.memory_gib 4 shares its host. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.control: writes out/obs.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.control: its guidance names mujoco

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo controls and forward dynamics](https://mujoco.readthedocs.io/en/stable/programming/simulation.html) · Reviewed 2026-12-12 · physics.control accepts one ctrl value per actuator, held for steps. Zero steps observes state. Check reset, keyframe and input identity when interpreting session continuity.
  **Limit** · The worker refreshes derived data after integration. Position, velocity and sensor observations have different meanings. No per-step control sequence is consumed by a single call.
