# log.write

Render Box operation · `op:log.write`

Writes the record of a batch of episodes (the rollouts.npz of env.rollout with record states, demo.generate or dataset.read) as a robot log.

- Source: ops.py (OPS['log.write'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: log.write, 写入机器人日志包

## Guidance

Writes the record of a batch of episodes (the rollouts.npz of env.rollout with record states, demo.generate or dataset.read) as a robot log. form mcap (the default) writes out/log.mcap: one channel per array (/episode/actions, /episode/observations, /episode/states, /episode/rewards) with one JSON message a control step ({episode, step, data}) and /episode/summary at each episode's end, log time (step + episode offset) / hz (default 20); Foxglove and the mcap tools open it and log.read reads it back. form hdf5 writes every array to out/log.hdf5. out/report.json gives the file's sha256, episodes and messages. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for episode records as robot logs. Not for reading logs: use log.read.

## Choice

- Best for: episode records as robot logs
- Not for: reading logs
- Instead: `log.read`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['log.write'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one JSON message per array and control step, a batch of 50 episodes of a few hundred steps is taken
- Evidence (limits, row): ops.py OPS['log.write'] params and guidance
- Evidence (instead, row): ops.py OPS['log.read'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row log.write: writes out/report.json

## Linked from

- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MCAP file format specification](https://mcap.dev/spec) · Reviewed 2026-12-14 · log.write writes the magic, header, schema, channel and message records with JSON message encoding, then data end and footer.
  **Limit** · No chunks, indexes or summary section are written; readers that need an index rebuild it (mcap recover).
