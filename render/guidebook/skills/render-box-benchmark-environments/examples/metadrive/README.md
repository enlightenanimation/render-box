# Example: MetaDrive's default task as a Render Box environment package (an equivalent, not the engine)

Source read: `metadrive/envs/metadrive_env.py` (metadriverse/metadrive, Apache-2.0): the default config, the
reward function and the end conditions. Written, not run. Lines we could not confirm are marked `unverified`.

## Calls, in order (operations that exist today)

1. `world_create {files: [env/env.json, env/map.json, env/env.py, env/task.json, hidden/*, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `sandbox.run`: a script imports `env.py` (Gymnasium 1.4 and NumPy are in the image), runs
   `gymnasium.utils.env_checker.check_env`, drives a pure-pursuit law over the lookahead points and writes a
   top-down picture of the road and the driven path with matplotlib.
3. `sandbox.run`: the pure-pursuit law exported to `hidden/reference/policy.onnx` (a small fixed network fitted
   to it), then `hidden/verify.py` on a zero policy (expected 0: the car does not move) and on the reference.
4. `world_export`, `render ale export task.rwb`, `render ale lint`.

`physics.run` has no part here: there is no MJCF. That is the finding.

## Covers

The task's shape: a road of blocks with 3 lanes of 3.5 m, a random spawn lane, steering and throttle in
[-1, 1], reward = progress + 0.1 × relative speed with +10 on arrival and -5 on leaving the road, episode end
on arrival or leaving the road, 1,000 steps, success rate as the metric.

## Leaves out

Almost everything that makes MetaDrive a simulator: Bullet vehicle dynamics, traffic vehicles (density 0.1) and
their crashes, the block set beyond straight and curve (ramps, roundabouts, intersections, tollgates) and the
procedural draw of a new map a seed, lidar (240 lasers), side and lane-line detectors, the navigation vector,
camera observations, real-scenario replay through ScenarioNet (nuScenes, Waymo, nuPlan), multi-agent and
safe-RL variants.

## What this taught the package form

- A driving suite needs **`env/map.json`** (a road network: blocks, or OpenDRIVE) in place of `scene.xml`, and
  `env.json` must name an engine other than MuJoCo. `render.robot_env.v1` should allow `engine.name` to be a
  listed non-MuJoCo runtime with its own scene file, or driving stays outside the package form.
- The honest route for this suite is to **carry MetaDrive itself** (Apache-2.0, pip-installable; it needs
  Panda3D headless in the image) and write only the config and the verifier; the build list has this as rank 35.
  Until then this package gives the task's contract and nothing of its difficulty.
- `success.json` needs an atom that reads an **environment flag** (`info` key) when the runtime is not ours.

## Package form

MetaDrive is not a MuJoCo suite: `env/env.py` is a small equivalent with its own vehicle model, and `env/scene.xml` is a stand-in (a plane and a box). `env/robot.json`, `env/reset.json` and `env/observe.json` state what `env.py` does, in the package's words.
