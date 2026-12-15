# dataset.read

Render Box operation · `op:dataset.read`

Reads an outside demonstration dataset into the record form env.rollout saves, so policy.train clones it, env.rollout replays its actions and log.write logs it.

- Source: ops.py (OPS['dataset.read'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: dataset.read, 读取机器人数据集

## Guidance

Reads an outside demonstration dataset into the record form env.rollout saves, so policy.train clones it, env.rollout replays its actions and log.write logs it. dataset is a LeRobot dataset folder as a .zip (meta/info.json and the Parquet tables under data/), a robomimic, Minari or D4RL .hdf5 (form found from its groups, or name it), or a record .npz. Low-dimensional observation keys are joined side by side, in obs_keys' order when given (else sorted); image and video keys are named in skipped and never read. action_key names LeRobot's action column (default action). Writes out/rollouts.npz (steps, success, diverged, returns, actions, rewards, observations [episode, step + 1, numbers], NaN after each end) and out/report.json (observation_keys with widths, action_dim, skipped, success_known and rewards_known: a dataset without them gets none invented, output_hash). RLDS TFRecords need TensorFlow Datasets and are refused by name. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for importing LeRobot demonstrations as records. Not for making new demonstrations: use demo.generate.

## Choice

- Best for: importing LeRobot demonstrations as records
- Not for: making new demonstrations
- Instead: `demo.generate`
- Costs: cpu on cpu, start 45.0 s, 3.0 s per call (estimate)
- Limits: RLDS TFRecords need TensorFlow Datasets and are refused by name; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['dataset.read'] guidance
- Evidence (costs, estimate): design estimate, not a live call: reading a few hundred low-dimensional episodes from HDF5 or Parquet takes seconds
- Evidence (limits, row): ops.py OPS['dataset.read'] params and guidance
- Evidence (instead, row): ops.py OPS['demo.generate'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row dataset.read: writes out/report.json

## Linked from

- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LeRobot dataset format (Hugging Face LeRobot)](https://github.com/huggingface/lerobot) · Reviewed 2026-12-14 · dataset.read reads meta/info.json and the Parquet episode tables by episode_index and frame_index; observation.\* columns are the state and action the action.
  **Limit** · Video and image features are named in skipped and never decoded.
- [robomimic: dataset structure](https://robomimic.github.io/docs/datasets/overview.html) · Reviewed 2026-12-14 · dataset.read reads data/demo_N/obs, actions, rewards and dones, and env_args from the data group's attributes.
  **Limit** · Image observation keys are skipped; nothing is replayed in robosuite.
