# The package form

One form holds every robot environment package: the form the loader (`rbenv`) reads. A package is data, never prose
to be interpreted: a value the loader cannot read is a fault the lint names, and an exporter refuses it by name
(`EXPORT_SHAPE_UNSUPPORTED`). What a benchmark says that the form cannot is kept beside the data under `native` or
`not_in_the_form`, where a person reads it and no program does.

## Files

| File | Holds |
|---|---|
| `env/env.json` | `kind: render.robot_env.v1`, `id` (lowercase slug), `engine`, whole `sim_hz` and `control_hz` (one a multiple of the other), `horizon`, `files` (path to sha256, written by `robot_env.seal`) |
| `env/scene.xml` | the MJCF scene; every actuator is named |
| `env/robot.json` | `base` (a body), `actuators` (names, in action order), `controller`, `action {low, high}`, and `end_effector` (a site) only when a task-space controller or a reward uses it |
| `env/reset.json` | `kind: render.reset.v1`, `fixed`, `variables`, `reject`, `settle_steps`, `frozen {count, seed}` |
| `env/observe.json` | `keys`: a list of reads |
| `env/task.json` | `instructions`: one or more phrasings |
| `env/objects.json` | `objects`: rows of `body`, `role` (`fixture` or `object`), `category`, `licence`, `made_by` (`cad.build`, `blender`, `real2sim` or `carried`; a shape written in the scene itself is `carried`), and for an `object` its `mass` in kg |
| `hidden/success.json` | `kind: render.predicate.v1` with `success` (a node), `reward` (terms), or both; `cost` and `terminate` when the benchmark has them |
| `hidden/eval.json` | `episodes`, `metric` (`success_rate`, `mean_return` or `spl`), `seeds` |
| `hidden/episodes.npz` | the frozen starts, drawn once by `rbenv.episodes(package, count, seed)` |

Write in this order: the files, `render env seal`, the frozen list (`rbenv.episodes`, saved as `hidden/episodes.npz`
or as lists in `hidden/episodes.json`), then `seal` again. Until the list exists the lint answers `ROBOT_ENV_EPISODES`.

A flexible body (`flexcomp`: cloth, rope, a soft solid) is addressed a vertex at a time. MuJoCo names one body a
vertex, `<name>_0` to `<name>_(n - 1)` for a grid of `count` vertices, and a read, a reset or an atom takes one like
any body: `body:cloth_0/pos`. Hold a corner by a `connect` between a driven body and that vertex.

`step` answers `info["diverged"]` true when a state is not finite or MuJoCo found a bad acceleration in the step.
MuJoCo then starts the world again from its default state, so the numbers that follow are finite and mean nothing.

## Controllers

`joint_position`, `joint_velocity` and `torque` write the action to the named actuators. `ik_pose`, `osc_pose` and
`mocap_weld` move `end_effector` and take the gripper's actuators as the last action entries. Any other word is a fault.

## Reset

- A target is `qpos` or `qvel` (the whole vector; `qpos` is added to the model's default), `joint:<name>/qpos` or
  `/qvel`, `body:<name>/pos`, `/pos.xy`, `/pos.z`, `/quat` or `/yaw`, or `site:<name>/pos` or `/pos.xy`.
- `fixed` maps a target to numbers.
- A variable draws by exactly one of `uniform {lo: [..], hi: [..]}`, `normal {mean: [..], sd: [..]}` or
  `choice: [..]` (a choice of cells or values). `noise` adds a uniform spread to a draw, `on` places it on a site,
  and `yaw: [lo, hi]` turns it. A one-number draw on a whole vector applies to every entry.
- `reject` lists atoms; a start any of them holds for is drawn again.

## Observation reads

A key is `{name, read, dim}` with one of:

- `qpos` or `qvel`: the whole vector. `joints: [names]` keeps those joints, `slice: [from, to]` a range.
- `<kind>:<name>/<field>`: joint `qpos`, `qvel`; body `pos`, `pos.xy`, `pos.z`, `quat`, `up`, `linvel`, `angvel`;
  site `pos`, `pos.xy`, `pos.z`, `quat`; actuator `ctrl`, `force`. Fields of one name join with `+`
  (`body:cup/pos+quat`); two names are two keys.
- `lidar: {from, to: [refs], bins, max}`: a range sensor, one closeness for each bin around `from`.

Options: `minus: "default"` (or another read) subtracts, `apply: cos | sin | cos_sin`, `clip: [lo, hi]`,
`privileged: true` keeps the key out of the policy's view.

## Predicates, rewards and costs

A node is `{and: [..]}`, `{or: [..]}`, `{not: node}`, `{held: {steps, of: node}}` or an atom.

| Atom | Reads | Compared by |
|---|---|---|
| `in`, `on` | `a` inside or resting on the box site `region` (its name, bare or as `site:<name>`) | true or false |
| `contact`, `upright`, `static` | bodies `a` (and `b`) | true or false |
| `distance`, `distance_xy` | between `a` and `b` | `lt`, `gt`, `lo`, `hi` |
| `offset`, `velocity` | `a` (minus `b`) along `axis` x, y or z | the same |
| `height`, `speed`, `spin`, `up` | the body or site `a` | the same |
| `joint`, `cos`, `sin`, `joint_velocity` | the joint `joint` | the same |
| `control` | the mean squared action | the same |

`lt` and `gt` are the only words for below and above; `lo` and `hi` give a band. A reference is `body:<name>` or
`site:<name>`.

A reward term is an atom with `tolerance {lo, hi, margin}` and an optional `weight`: it scores 1 inside the band and
falls to 0 over `margin` outside it; a null bound is open. The reward is the weighted mean of the terms, in 0 to 1.
`cost` holds terms of the same shape and reports the weighted sum of what each term misses, as `info["cost"]`.
`terminate` is a node that ends the episode. A benchmark whose reward is not a bounded sum states under `form` what
its terms stand for, and keeps the original under `native`.

## A robot the scene does not carry

Every example loads on a machine with no robot library. Where the scene names a robot file the package does not
hold, the package carries a stand-in at that path: primitive shapes with the real robot's joint and actuator names
and ranges. The file opens with a `STAND-IN` comment, and `env/robot.json` says so:

```json
"stand_in": {"file": "panda.xml", "real_model": "Franka Emika Panda", "licence": "Apache-2.0", "joint_ranges": "..."}
```

`stand_in.real` names the real model: `model` (its key below), `file`, `repository`, `commit`, `directory`, `licence`.
The worker image fetches each at bake into `/opt/tools/share/robot-models/<key>`, one directory of one repository at
one commit with its licence. The loader builds the scene with the real file in the stand-in's place and keeps it
only when the widths (`nq`, `nv`, `nu`) and every actuator, joint, body and end-effector name agree with the
stand-in; otherwise the stand-in runs. `Core.robot_model` and `report.json` of `env.rollout` say which one ran
(`ran`: `scene`, `real` or `stand_in`) and, for a stand-in, `why`. No real model has been loaded yet: until a baked
image runs the examples, every `real` row is unverified.

| key | repository | commit | directory | licence | file |
|---|---|---|---|---|---|
| `franka_emika_panda` | google-deepmind/mujoco_menagerie | `c78175e250ba` | franka_emika_panda | Apache-2.0 | panda.xml |
| `aloha` | google-deepmind/mujoco_menagerie | `c78175e250ba` | aloha | BSD-3-Clause | aloha.xml |
| `trossen_wx250s` | google-deepmind/mujoco_menagerie | `c78175e250ba` | trossen_wx250s | BSD-3-Clause | wx250s.xml |
| `hello_robot_stretch_3` | google-deepmind/mujoco_menagerie | `c78175e250ba` | hello_robot_stretch_3 | Apache-2.0 | stretch.xml |
| `unitree_h1` | google-deepmind/mujoco_menagerie | `c78175e250ba` | unitree_h1 | BSD-3-Clause | h1.xml |
| `unitree_go1` | google-deepmind/mujoco_menagerie | `c78175e250ba` | unitree_go1 | BSD-3-Clause | go1.xml |
| `adroit_hand` | Farama-Foundation/Gymnasium-Robotics | `600a0b425b5a` | gymnasium_robotics/envs/assets/adroit_hand | MIT | none: the original ships whole task scenes (adroit_door.xml and its siblings), not a hand file that drops into this scene |
| `nv_ant` | isaac-sim/IsaacGymEnvs | `aeed298638a1` | assets/mjcf | BSD-3-Clause | nv_ant.xml |
| `myo_elbow` | MyoHub/myo_sim | `5cd36ee4d823` | myo_sim/models/legacy/elbow | Apache-2.0 | myoelbow_1dof6muscles.xml |
| `robosuite_panda` | ARISE-Initiative/robosuite (already in the image) |  |  | MIT | none: built from an arm file and a gripper file at load |

A stand-in proves the package's data, not the
robot's dynamics: train and score on the real model. A robot file that is neither carried nor stood in for is
refused by name: `ROBOT_FILE_MISSING`.

## The answer form

A benchmark that scores an answer instead of running a control loop (a CAD part, a pose, an edited scene's render, a laid-out
room) is a package whose `env/env.json` `engine.name` is `answer`. It holds no scene, robot or reset:

| File | Holds |
| --- | --- |
| `env/task.json` | `instructions`, and `answer`: `kind` is `points`, `pose`, `image` or `scene`, or `program` with its `language`, `made_by` (the operation that runs it, such as `cad.build` or `blender.render`) and what it `produces` |
| `env/inputs.json` | `inputs`: small inputs written out as numbers or text; `refs`: the benchmark's own data by `url` and `licence`, never copied |
| `hidden/score.json` | `render.answer_score.v1`: a `metric` of `chamfer`, `bop_ar` (MSSD and MSPD recall), `photometric_loss` or `scene_checks` (object count and collision), its `params`, a `reference` (or `reference_input`, an input the agent also sees, such as a goal image) and `pass_at` |
| `hidden/sample.json` | `oracle`, an answer that passes, and `wrong`, one that fails |

The lint (`ROBOT_ENV_ANSWER`) checks that the metric reads what the answer produces and scores both sample answers.
`render env score <folder> [--answer produced.json]` prints `{metric, value, pass, parts}`; an answer the metric cannot read
scores `invalid` (it counts toward an invalidity ratio). The examples (`ci/benchmark_packages_answers.py`): bop, blendergym,
cad-recode, cadagentbench, cadbench, fusion360-gallery, sceneeval, text2cad. A judge's metric is not in this form: cadbench keeps
only the checkable part (object count and collision), and openeqa (free text an LLM scores) has no package; nor is a score from a
simulator the package cannot carry (buildarena, frontier-eng).

## Outside the form

A package that no rigid-body scene can hold is listed by name and not loaded: `virtualhome` (a symbolic scene
graph), and `carla-leaderboard` and `metadrive` (a road network in another engine).

## Proof

An example counts only when the proof loads it, resets it, steps it 200 control steps and gets a reward each step.
`solution/policy.py`, where a package has one, is its scripted policy: `act(obs, step)` returns the action.

An example package carries no binary file: its frozen episodes are `hidden/episodes.json`, the columns of `hidden/episodes.npz` as lists of numbers. The loader, the lint, the RoboVerse bundle (which writes its `init.npz` from the lists) and the Gymnasium scoring id read either.

## Two optional parts: a building and a road network

`env/layout.json` (`render.layout.v1`) is a building's plan, in metres with z up: `rooms` (`id`, `type`, `floor` as
`[x, y]` corners), `openings` (`type` door or window, the one or two `rooms` it serves, its `segment` on their wall,
`height`, `sill`), `objects` (`id`, `category`, `room`, `position`, `yaw_deg`, and where known `asset` and `parent`),
`wall_height` and an `agent` start. `exporters/procthor_house.py` writes it as a ProcTHOR house (`house.json`); its
notes list every object and opening that still needs an id from AI2-THOR's own asset library.

`env/roads.json` (`render.roads.v1`) is a road network with its actors: either `map`, the name of a map another
simulator holds (a CARLA town), or `roads` (`id`, `centre` as `[x, y]` points, `lanes`, `lanes_opposite`,
`lane_width`); and `actors`, exactly one of them `ego`, each at `position` `[x, y, yaw_deg]` or on a `road`, `lane`
and `s`, with a `speed` and a `route`. Lanes count from 0 beside the centre line; -1 and -2 are the lanes of the
opposite direction. An actor of `type` `pedestrian`, `wheelchair` or `animal` is written as a Pedestrian. `exporters/openscenario.py` writes OpenSCENARIO text (`.xosc`) and, for drawn
roads, the OpenDRIVE network it names (`.xodr`). It places actors and assigns routes; manoeuvres, triggers and end
conditions stay in the package's task and predicate. A `route` is a list of `[x, y]` waypoints; the scenario holds one
empty Story and two waypoints or more a route (a route of one starts where the actor stands), as the OpenSCENARIO 1.0
schema asks. Roads that cross are not joined into a junction.

Both parts ride in a whole package. `render env export` lints first, so a folder that holds a road network and no
scene is refused (`ROBOT_ENV_MISSING`); called as functions, the two exporters read their part alone. The `metadrive` and `carla-leaderboard` examples carry the
part. Neither output has been read by its own simulator, and nothing steps these two packages here.

## What each exporter takes

`render env export <folder> --to <form> --out <dir>` lints the package and writes one benchmark's own files. What a
form cannot say is refused by name, with the read, reset or atom that stopped it.

| `--to` | Takes | Refuses |
|---|---|---|
| `gymnasium` | any package the loader runs | `GYMNASIUM_RUNTIME_UNSUPPORTED` |
| `mjx` | reads by field (`joint:<name>/qpos`, or `qpos` and `qvel` with `joints`; body and site positions); a reset that draws single joints; the atoms `distance`, `height`, `joint`, `cos` and `sin` | `MJX_RESET` (a `reject` rule, a moved body or site), `MJX_READ` (the whole vector, `up`), `MJX_ATOM` (`velocity`, `up`, `control`), `MJX_HELD` |
| `isaac-lab` | joint position and velocity reads; a uniform draw a joint; the atoms `distance`, `height`, `joint`, `cos` and `sin`; a `terminate` node; a fixed or a floating base | `ISAAC_LAB_OBSERVATION`, `ISAAC_LAB_RESET`, `ISAAC_LAB_ATOM`, `ISAAC_LAB_ACTUATOR` (an actuator on a site, such as a rotor; two actuators on one joint) |
| `dm-control` | the `torque` controller and reward terms | `DM_CONTROL_CONTROLLER`, `DM_CONTROL_NEEDS_REWARD`, `DM_CONTROL_OBSERVATION` |
| `roboverse` | one scene file; a goal of `on`, `in` and `joint` atoms joined by `and` | `ROBOVERSE_GOAL` |
| `maniskill` | a table-top scene whose objects are primitives | `MANISKILL_NEEDS_URDF` |
| `pddl` | a symbolic package (`env/graph.json`) | |
| `procthor` | `env/layout.json`; a room type outside ProcTHOR's four is kept and listed in the notes | `LAYOUT_PART` |
| `openscenario` | `env/roads.json` | `ROADS_PART` |

A walking reward is a `velocity` term, which the MJX and Isaac Lab forms do not hold yet: train a gait through the
Gymnasium id. Four more writers are functions, because they need a rollout record or start poses beside the package:
`exporters/demonstrations.py` (robomimic, D4RL, Minari, LeRobot), `exporters/rlds.py`, `exporters/habitat_episodes.py`
and `exporters/molmospaces_episodes.py`.
