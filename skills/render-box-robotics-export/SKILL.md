---
name: render-box-robotics-export
description: Package a finished Render Box world (a Real2Sim scene, robot model or hardware design) as an ALE robotics task folder, with the agent-visible files apart from the verifier's ground truth and hidden instances from forks, then lint it. Use when a world is ready to become a benchmark task.
---

# Export a world as an ALE task

ALE (Agent's Last Exam) runs a task from a folder: `task.toml`, `instruction.md`, `environment/` (what the agent's
machine is built from and sees), `tests/` (the verifier, run apart from the agent) and `solution/` (the oracle).
`render ale export` writes that folder from a world export, and `render ale lint` checks it. Both run on your own
computer from the `.rwb` that `world_export` answers: every byte is checked against the world's SHA-256 manifest,
and the same world always gives the same folder, byte for byte. Read `render-box-worlds` first.

For a saved trace, use `physics.measure` with the unchanged model and assets. Keep collision filters intact.
The penetration result gives the deepest contact across the scene and its time per row. Selecting a body does
not limit that result to the body. If the question requires contact depths for one part, flag the missing
measurement and keep the original trace for separate analysis.

## Lay the world out

One version of the task world holds:

| Path | Becomes | Holds |
| --- | --- | --- |
| `ale/task.json` | `task.toml`, `tests/assets/metric.json` | `render.ale_task.v1`: `platform`, `slug`, `keywords`, `notes`, `metric`, `budgets` |
| `ale/instruction.md` | `instruction.md` | What the agent must do and where it writes: `/home/user/submission/` |
| `visible/**` | `environment/assets/**` | Calibrated photos, spec and drawing PDFs, a practice scene |
| `hidden/verify.py` | `tests/verify.py` | The verifier: writes `{"reward": r}` with `r` in [0, 1] |
| `hidden/**` | `tests/assets/**` | Ground truth: reference meshes, MJCF, poses, tolerances |
| `solution/solve.sh`, `solution/**` | `solution/` | The oracle, which must score 1 |
| `env/**` (optional) | `environment/assets/env/**` | A robot environment as files, `render.robot_env.v1`: see below |

Every other path (work files, `.blend` scenes, X-Ray renders, logs) stays out of the task, so keep working files
anywhere else in the world. `ale/task.json`:

```json
{"kind": "render.ale_task.v1", "platform": "robotics", "slug": "mug-pose-twin",
 "keywords": ["real2sim", "pose"], "notes": "One AHa-3D pose pass; physics check stable.",
 "metric": {"name": "pose_within_tolerance", "lo": 0, "hi": 1},
 "budgets": {"agent_timeout_s": 3600, "verifier_timeout_s": 600, "build_timeout_s": 1800,
             "cpus": 4, "memory_mb": 8192, "storage_mb": 16384, "gpus": 0}}
```

The metric scores the outcome (pose error inside tolerance, joints that reach, a part that fits). Never a time.

## Make the hidden instances

A hidden instance is the same task with something the agent never saw changed: another object pose, mass, light or
seed. Make each one as a fork of the task version (`world_create {fork: {world, version}}`, or `world_branch`), write
its files under `instance/` in the fork, and name the forks `i0`, `i1`, ... with no gap. The verifier reads
`tests/assets/instances/<id>/` and scores the submission on each. Run the physics check (`physics.run`,
`physics.measure`) on every instance before you export: an instance whose scene explodes or interpenetrates
scores the simulator, not the agent.

To attribute a sampled overlap to one body or geom, use the optional [local contact depth diagnostic](contact_depth.md) with the original model and trace. It cannot detect contacts between samples.

## Export and lint

1. `world_export {world_id, versions: "head"}` for the task world and for each fork; fetch each `.rwb` from its link.
2. `render ale export task.rwb --instance i0=f0.rwb --instance i1=f1.rwb ... --out <ale checkout>`. It writes
   `tasks/<platform>/<slug>/` and answers `{task, files, assets, instances, provenance}`. `--version N` exports an
   earlier version.
3. `render ale lint tasks/<platform>/<slug>` answers `{pass, faults: [{code, message}]}`. Export already lints what
   it writes and leaves the last good folder in place on a fault.
4. Prove the verifier: run `tests/verify.py` once on an empty submission (reward 0) and once on the oracle's output
   (reward 1), each in a fresh `sandbox.run` with the task folder as input. Both are what `ale validate` checks.

## A robot environment as files

For a policy task, write the environment as data so one runtime can load it. `env/env.json`
(`render.robot_env.v1`: `id`, `units`, `sim_hz`, `control_hz`, `horizon`, the `engine` pin, and `files`, the sha256
of every other `env/` file) sits beside `scene.xml` (MJCF), `objects.json`, `robot.json`, `task.json`,
`reset.json` (`render.reset.v1`) and `observe.json`. The verifier's half is `hidden/success.json`
(`render.predicate.v1`: `and`, `or`, `not`, `held` over the atoms `distance`, `height`, `joint`, `on`, `in`,
`contact`, `upright`, `static`, or reward terms), `hidden/eval.json` and `hidden/episodes.npz` (`states`, a row an
episode). `render env seal <folder>` writes the `files` table; `render env lint <folder>` answers
`{pass, faults}`. `render ale export` lints the package and refuses on its first fault. The lint proves the files
agree with each other (names in the scene, hashes, episode count); it runs no simulator, so roll the scene out
with `physics.run` before you trust it. In a `sandbox.run`, put `/opt/render/render/worker` on `sys.path` and `import rbenv`: `rbenv.Core(folder)` loads the package into MuJoCo
(`reset(seed=)` or `reset(episode=k)`, `step(action)`), `rbenv.episodes(folder, count, seed)` draws the frozen
list, and `rbenv.register(folder)` gives Gymnasium the id `rb/<id>-v0`. It drives `joint_position`,
`joint_velocity` and `torque` directly; with `ik_pose`, `osc_pose` or `mocap_weld` the action is `[dx, dy, dz]`
(a step of `controller.scale` metres, default 0.02) then one number a gripper actuator, position only.

`render env export <folder> --to <form> --out <dir>` (`gymnasium`, `maniskill`, `pddl`, `mjx`, `isaac-lab`,
`dm-control`, `roboverse`, `procthor`, `openscenario`; the package form says what each takes) writes a benchmark's own files from a
linted package: a module that registers the package with Gymnasium (`--with-hidden` adds the evaluation id), a
ManiSkill task class for primitive table-top scenes, or PDDL for a symbolic package. What a form cannot say is
refused by name (`MANISKILL_NEEDS_URDF`, `GYMNASIUM_RUNTIME_UNSUPPORTED`); the ManiSkill and PDDL files have not
been loaded by those tools here.

Score a policy with `env.rollout {package: <zip of the folder>, policy: policy.py | actions.npz}`: it runs
`act(obs)` in the loop on the frozen episodes (or `count` resets from `seed`) and writes `out/metrics.json`
(`success_rate` with its Wilson 95% interval, `mean_return`, `diverged`) and `out/rollouts.npz`; `record: states`
keeps every state and action. Before you export a task, a zero policy must score 0 and your scripted expert 1.

Train a small policy with `policy.train {package, method: clone | search}`. `clone` copies recorded episodes
(`episodes`: the `rollouts.npz` of `env.rollout` with `record: states`) into a tanh network; record whole episodes,
on a package scored by reward terms, so the record shows the robot holding the goal and not only the way there.
`search` is augmented random search on the package's own return, which needs reward terms: a predicate alone pays
only on the step of success. Both write `out/policy.json` and `out/weights.npz`; score them with
`env.rollout {package, policy: policy.json, weights: weights.npz}`, which runs none of your code. It trains on
observation numbers only: no camera observations, no action chunks, no transformer or diffusion policy.

## Refusals

| Code | Fix |
| --- | --- |
| `ALE_WORLD_INVALID` | The version lacks `ale/task.json`, `ale/instruction.md`, `hidden/verify.py` or `solution/solve.sh`, or `task.json` is not a whole `render.ale_task.v1`. |
| `ALE_INSTANCE_NOT_A_FORK` | An instance bundle's first version does not have the task world as parent: fork it from the task world. |
| `ALE_INSTANCES` | Instances are not `i0..iN` with no gap, or there are none. |
| `ALE_METRIC_RANGE` | The metric is not over [0, 1]. Normalise it. |
| `ALE_WALL_CLOCK_METRIC` | The metric names a time, or `verify.py` reads a clock. Score the result, not the speed. |
| `ALE_BUDGET` | A budget is outside its bounds (`ale.BUDGET_BOUNDS`). |
| `ROBOT_ENV_MISSING`, `ROBOT_ENV_SCHEMA`, `ROBOT_ENV_HASH`, `ROBOT_ENV_SCENE`, `ROBOT_ENV_NAME`, `ROBOT_ENV_PREDICATE`, `ROBOT_ENV_EPISODES`, `ROBOT_ENV_LEAK` | The package's files disagree; the message names the file and field. Fix it, `render env seal`, lint again. |
| `ALE_HIDDEN_LEAK` | A visible file equals a verifier or oracle file, or names a hidden path. Move it under `hidden/`. |
| `ALE_ASSET_HASH_MISMATCH` | `environment/assets.sha256` and the asset bytes differ. Export again; never edit a task by hand. |
| `ALE_UNKNOWN_KEY`, `ALE_TASK_INVALID`, `ALE_SCHEMA_VERSION`, `ALE_ARTIFACTS`, `ALE_VERIFIER_NOT_SEPARATE`, `ALE_BASE_UNPINNED`, `ALE_VERIFIER_MISSING`, `ALE_SOLUTION_MISSING`, `ALE_UNEXPECTED_FILE` | The folder was edited by hand. Export it again from the world. |

## What is fixed

`schema_version = "1.4+ale.1"`, `artifacts = ["/home/user/submission"]`, `[verifier] environment_mode =
"separate"`, the agent without network, `FROM ghcr.io/agentslastexam/container-ubuntu22-base:0.1.1`, and
`tests/test.sh` running `python3 verify.py`. ALE's robotics task repository is private: these follow its public base
task repository and its engine's documented lint, so check a first task with ALE's own `ale lint` and `ale validate`
before you send a batch, and add what they find to `lessons.md`.

## Choosing and checking image components

Read URDF structure with `yourdfpy` and inspect XML with `lxml`. When exporting structured parameters, preserve TOML values with `tomlkit` and read plain YAML data with `pyyaml` safe loading. Compare the resolved mesh paths, joint axes and limits to the source before stepping.

For rigid-body transforms the native dependencies include `libpinocchio`, `cmeel-boost` and `eigenpy`. If the module cannot load, check the matched native versions first. For a mesh that disappears, separate description parsing (`cmeel-urdfdom`) from asset loading (`cmeel-assimp`). Compare a known joint pose before debugging collision distances in `coal`. For occupancy data check `cmeel-octomap` resolution. With `cmeel-qhull`, inspect nearly coplanar points if convex hull construction fails.
