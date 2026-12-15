# rl.train

Render Box operation · `op:rl.train`

Trains a policy by reinforcement learning in one robot environment package (render.robot_env.v1 .zip), or in another simulator through its step adapter (a render.sim_env.v1 .json naming simulator crowd.run, vehicle.run (drone rotors...

- Source: ops.py (OPS['rl.train'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: rl.train, 强化学习策略训练

## Guidance

Trains a policy by reinforcement learning in one robot environment package (render.robot_env.v1 .zip), or in another simulator through its step adapter (a render.sim_env.v1 .json naming simulator crowd.run, vehicle.run (drone rotors with ground effect, Fossen boat, Pacejka car, wheeled robot), orbit.run (low-thrust spacecraft) or a reduced model: reduced.thermal, reduced.pour, reduced.scoop, reduced.cloth, reduced.soft, reduced.field, reduced.particles), on CPU, one world at a time. algorithm ppo (the default) collects rollout_steps (1024) a round, estimates advantages with GAE and takes clipped steps (clip 0.2, epochs 6, batch 64); sac keeps a replay buffer, two Q networks with following targets and a tuned temperature, and steps after warmup (500) random steps. steps (20,000) control steps in all; hidden ([32, 32]) the tanh layers; lr, gamma (0.97), seed. The reward is the package's own. Writes out/policy.json and out/weights.npz in the shared policy contract (kind mlp, obs_norm, act_scale; act_offset is the middle of the action range), which env.rollout runs and policy.check exports to ONNX, and out/training.json: the mean return of the deterministic policy on eval_episodes (5) fixed resets before training and after each round, start_return, final_return, output_hash. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for reinforcement learning in an environment. Not for cloning demonstrations: use policy.train.

## Choice

- Best for: reinforcement learning in an environment
- Not for: cloning demonstrations
- Instead: `policy.train`
- Costs: cpu on cpu, start 45.0 s, 120.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['rl.train'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a small NumPy network and MuJoCo C step a tabletop scene a few thousand control steps a second on one core; 20,000 PPO steps a
- Evidence (limits, row): ops.py OPS['rl.train'] params and guidance
- Evidence (instead, row): ops.py OPS['policy.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row rl.train: writes out/policy.json

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Schulman et al. (2017), Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347) · Reviewed 2026-12-14 · rl.train's ppo takes clipped-surrogate steps on advantages from collected rollouts.
  **Limit** · One world at a time on CPU with small NumPy networks, not the many parallel workers of the paper.
- [Schulman et al. (2015), High-Dimensional Continuous Control Using Generalized Advantage Estimation](https://arxiv.org/abs/1506.02438) · Reviewed 2026-12-14 · rl.train's ppo estimates advantages with GAE (lambda 0.95).
  **Limit** · A horizon cut bootstraps from the value of the state it was cut at, an approximation.
- [Haarnoja et al. (2018), Soft Actor-Critic Algorithms and Applications](https://arxiv.org/abs/1812.05905) · Reviewed 2026-12-14 · rl.train's sac uses two Q networks with slowly following targets, a tanh-squashed Gaussian actor and a tuned temperature toward an entropy target of minus the action count.
  **Limit** · One gradient step per control step from a single world; no parallel collection.
