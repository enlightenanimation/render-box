# demo.generate

Render Box operation · `op:demo.generate`

Makes demonstrations in one robot environment package (render.robot_env.v1 .zip), or in another simulator through its step adapter (a render.sim_env.v1 .json: crowd.run, vehicle.run, orbit.run, reduced.thermal, reduced.pour,...

- Source: ops.py (OPS['demo.generate'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: demo.generate, 生成机器人示范轨迹

## Guidance

Makes demonstrations in one robot environment package (render.robot_env.v1 .zip), or in another simulator through its step adapter (a render.sim_env.v1 .json: crowd.run, vehicle.run, orbit.run, reduced.thermal, reduced.pour, reduced.scoop, reduced.cloth, reduced.soft, reduced.field or reduced.particles), with a scripted expert, no policy file of yours. expert plan (the default) is a sampling planner: at each control step it tries samples (32) action sequences of plan_steps (8) on copies of the simulation, scores them by the package's reward terms (each step worth 0.7 of the one before) plus a bonus at the success predicate, refits to the best fifth for iterations (4) rounds with spread (0.3 of the action range) as the first width, and takes the first action of the refitted mean; it needs reward terms in hidden/success.json. expert waypoints replays waypoints.json ({steps, actions, noise}): actions at control steps, linear between rows and held after the last, with seeded Gaussian noise per episode. Episodes are count (10) resets from seed or rows of the frozen list (episodes). keep success (the default) keeps only episodes that reached the success predicate. Writes out/rollouts.npz in env.rollout's record form (states, actions, rewards, observations; replay the actions with env.rollout, write robomimic, LeRobot, Minari or RLDS with the demonstration writers, clone with policy.train), out/metrics.json (the expert's success rate over every episode tried with its Wilson 95% interval, kept) and out/report.json with output_hash. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for making demonstrations in a robot environment. Not for importing outside datasets: use dataset.read.

## Choice

- Best for: making demonstrations in a robot environment
- Not for: importing outside datasets
- Instead: `dataset.read`
- Costs: cpu on cpu, start 45.0 s, 60.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['demo.generate'] guidance
- Evidence (costs, estimate): design estimate, not a live call: the planner steps samples x iterations x plan_steps trial control steps for every control step; 10 episodes of the reach scene
- Evidence (limits, row): ops.py OPS['demo.generate'] params and guidance
- Evidence (instead, row): ops.py OPS['dataset.read'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row demo.generate: writes out/metrics.json

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [de Boer, Kroese, Mannor and Rubinstein (2005), A tutorial on the cross-entropy method](https://doi.org/10.1007/s10479-005-5724-z) · Reviewed 2026-12-14 · demo.generate's plan expert samples action sequences, keeps the best fifth and refits the sampling mean and spread each round.
  **Limit** · A planner on the package's reward terms is only as good as those terms; a predicate alone gives it no slope and is refused.
