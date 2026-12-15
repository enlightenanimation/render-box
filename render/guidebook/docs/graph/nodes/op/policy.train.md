# policy.train

Render Box operation · `op:policy.train`

Trains a small policy on CPU for one robot environment package (render.robot_env.v1, the zip env.rollout takes) and writes it as a policy file: out/policy.json and out/weights.npz, which env.rollout runs as policy and weights, and...

- Source: ops.py (OPS['policy.train'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: policy.train, 训练机器人策略

## Guidance

Trains a small policy on CPU for one robot environment package (render.robot_env.v1, the zip env.rollout takes) and writes it as a policy file: out/policy.json and out/weights.npz, which env.rollout runs as policy and weights, and out/training.json, the curve. method clone (default) is behaviour cloning: episodes is the rollouts.npz of env.rollout with record states (a scripted expert, a replayed teleoperation or any policy worth copying; record whole episodes, on a package scored by reward terms, so the record shows the goal being held); its observations and actions are fitted by a tanh network (kind mlp, hidden default [32, 32], or kind linear) with Adam on the squared error of the action over its scale, for epochs passes (default 200), every fifth episode held out when there are five or more; only_success keeps the episodes that succeeded; diverged ones are never learned from. method search is reinforcement learning without a gradient, augmented random search (Mania, Guy and Recht, 2018): each of iterations (default 50) tries the weights moved by noise (default 0.05) along directions (default 8) random directions, both ways, on the same resets (default 4) drawn from seed, and steps by step_size (default 0.05) toward the top (default half) directions that returned more; kind linear by default, and the policy that scored best on a fixed set of resets is the one kept. The return is the package's own: its reward terms where hidden/success.json holds them, else 1 on the step of success, which is too sparse to search on, so give a package reward terms before method search. training.json holds first, last, improved and the curve (clone: the loss each epoch, with held_out_first and held_out_last; search: the mean return each iteration), the counts it ran on and output_hash; the same call repeats it. A falling loss is not a working policy: score the result with env.rollout on the package's frozen episodes and read success_rate and its interval. This is a small-policy trainer on observation numbers: no camera observations, no action chunks, no transformer or diffusion policy, no GPU; at most 2,000,000 recorded steps a clone and 20,000,000 simulation steps a search. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for small CPU policies by cloning or search. Not for reinforcement learning: use rl.train.

## Choice

- Best for: small CPU policies by cloning or search
- Not for: reinforcement learning
- Instead: `rl.train`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: at most 2,000,000 recorded steps a clone and 20,000,000 simulation steps a search; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['policy.train'] guidance
- Evidence (costs, estimate): design estimate, not a live call: cloning a few thousand recorded steps into a two-layer network takes seconds of NumPy, and a search of 50 iterations of 17 epi
- Evidence (limits, row): ops.py OPS['policy.train'] params and guidance
- Evidence (instead, row): ops.py OPS['rl.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row policy.train: writes out/policy.json

## Linked from

- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Mania, Guy and Recht: Simple random search provides a competitive approach to reinforcement learning (2018)](https://arxiv.org/abs/1803.07055) · Reviewed 2026-12-14 · policy.train method search is the paper's augmented random search: antithetic weight perturbations on shared resets, the best directions kept, the step divided by the spread of their returns.
  **Limit** · Render Box's search is its own NumPy loop over MuJoCo C, one episode after another on one core, with observation statistics taken once from random actions instead of the paper's running estimate; it is a small-policy trainer, not a policy-gradient or large-model one.
- [Ross, Gordon and Bagnell: A reduction of imitation learning and structured prediction to no-regret online learning (2011)](https://arxiv.org/abs/1011.0686) · Reviewed 2026-12-14 · The paper states why a cloned policy's errors compound outside the states its demonstrations visit, which is why the record should hold whole episodes and the result is scored in the loop.
  **Limit** · policy.train method clone is plain supervised cloning with none of the paper's interactive correction, so a policy drifts where the record shows no recovery; score it with env.rollout, never by its loss.
