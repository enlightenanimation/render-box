# legged_gym, one environment: velocity tracking on a terrain grid (written, not run)

Stands for the rough-terrain velocity task of legged_gym, Isaac Lab, mjlab, MuJoCo Playground and Unitree RL, rebuilt
as *equivalent tasks* on the MuJoCo that Render Box runs.

| File | Is |
| --- | --- |
| `env/generators/terrain.py` | the terrain generator: 5 difficulty levels by 4 kinds (pyramid slope, rough slope, stairs, stepping stones) as one height field, with start pads listed in `terrain.json` |
| `env/env.py` | the environment: PD position targets at 50 Hz over 200 Hz physics, command resampling, pushes, friction and mass randomization, eight of legged_gym's reward terms, fall termination |
| `hidden/verify.py` | the verifier: a submitted ONNX policy on hidden seeds, levels and instances; score = mean of (not fallen) x (1 - tracking error) |

## Calls, in order

1. Robot: a Unitree Go1 MJCF with its meshes as input files (MuJoCo Menagerie `unitree_go1`, BSD-3-Clause by its folder
   licence: read it). Write `scene.xml` that includes the robot file and `terrain.xml`, with torque actuators.
2. `sandbox.run {runtime: "python", entry: "generators/terrain.py", argv: ["0", "out"]}` writes `terrain.png`, `terrain.xml`, `terrain.json`.
3. `physics.run {model: scene.xml, steps: 2000, count: 64, qpos_noise: 0.1, measures: ["penetration", "energy", "limits", "speed"], frames: 4}`:
   every row stable on the start pad, and a look at the terrain. `physics.batch` with `count: 4096` for the fall test.
4. `sandbox.run` with `env.py`: zero and random actions for 20 episodes a level; returns finite, falls occur, no
   termination at step 0.
5. Instances: fork the world for each hidden terrain seed (`i0`, `i1`, ...), run steps 2 and 3 in each.
6. `world_export`, `render ale export`, `render ale lint`; prove the verifier at 0 (no policy) and with the oracle.

## Covered, and left out

Covered: the task definition (commands, reward terms and scales, termination, terrain kinds, pushes, randomization).
Left out: training (4,096 parallel robots on GPU; `physics.batch` cannot carry a policy, so the oracle policy must be
trained elsewhere or on CPU for hours), the terrain curriculum (`env.level` is set by the caller), height-scan
observations, actuator-network models, motor delay, the gap and pit sub-terrains, and an ONNX runtime in the
verifier's container, which is assumed. `# unverified:` marks lines that depend on a model's names or a file convention.

## Package form

The data files were written from `env/env.py`'s own numbers: `env/env.json`, `env/scene.xml` (it includes the robot and terrain files the calls above make), `env/robot.json`, `env/task.json`, `env/reset.json`, `env/observe.json` and `hidden/success.json`. The terrain generator is `env/generators/terrain.py`; `env/env.py` stays as the reference loop.
