# robot.fetch

Render Box operation · `op:robot.fetch`

Copies one robot model from the image's pinned set into out/robot/<robot>/, with its licence (LICENSE.robot-models) and its SOURCE.json (repository, commit, licence, model file).

- Source: ops.py (OPS['robot.fetch'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: robot.fetch, 获取机器人模型

## Guidance

Copies one robot model from the image's pinned set into out/robot/<robot>/, with its licence (LICENSE.robot-models) and its SOURCE.json (repository, commit, licence, model file). The set is what the image recipe pinned from open-licence repositories (MuJoCo Menagerie, Gymnasium Robotics, IsaacGymEnvs, MyoSuite: Apache-2.0, BSD-3-Clause or MIT); nothing is downloaded at call time. robot is the set's key (franka_emika_panda, unitree_go1, ...); a key the set does not hold fails ROBOT_NOT_PINNED and names the set. out/fetch.json records the source, the model file, the folder's files and bytes, and whether the model compiles alone (a model whose meshes sit in a sibling folder compiles only inside a scene). Next: robot.check on the model, then robot.convert or export.ros2. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for copying a pinned open robot model. Not for checking a description: use robot.check.

## Choice

- Best for: copying a pinned open robot model
- Not for: checking a description
- Instead: `robot.check`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['robot.fetch'] guidance
- Evidence (costs, estimate): design estimate: a copy of one model's folder inside the image and one compile
- Evidence (limits, row): ops.py OPS['robot.fetch'] params and guidance
- Evidence (instead, row): ops.py OPS['robot.check'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row robot.fetch: writes out/fetch.json
- uses [gymnasium](../tool/gymnasium.md) (`tool:gymnasium`): ops.py row robot.fetch: its guidance names gymnasium
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row robot.fetch: its guidance names mujoco

## Linked from

- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) · Reviewed 2026-12-14 · robot.fetch copies a model the image pinned from this collection at a fixed commit, with its own licence file.
  **Limit** · Models differ in quality and units; some compile only inside their scene. Run robot.check before use.
