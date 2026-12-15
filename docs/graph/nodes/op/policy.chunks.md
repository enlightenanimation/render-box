# policy.chunks

Render Box operation · `op:policy.chunks`

Trains a picture-and-action-chunk policy by behaviour cloning, on CPU.

- Source: ops.py (OPS['policy.chunks'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: policy.chunks, 图像动作块策略训练

## Guidance

Trains a picture-and-action-chunk policy by behaviour cloning, on CPU. params.record holds images (from dataset.render), observations and actions (env.rollout record: states, demo.generate or dataset.read). A two-layer convolution encoder (kernel 5 then 3, stride 2, channels [8, 16], relu) reads images[t] (one camera, or up to 8 as [episode, step, camera, h, w, c], their channels stacked) shrunk to image_size (32), joins observations[t + 1] and a tanh network (hidden [64]) answers the next chunk (8, up to 128) actions, actions past the episode's end masked. epochs (60), lr (0.003), batch (32), seed; holdout (0.2) of the episodes is kept out and scored. Writes out/policy.json (the policy contract with kind conv_chunk, its image input, conv layers, obs_norm, act_scale, act_offset, temporal_ensemble 0.01 for a runner that averages the chunks covering a step), out/weights.npz and out/training.json (loss curve, start_loss, final_loss, heldout_loss, output_hash). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for picture-and-action chunk policies by cloning. Not for state-only policies: use policy.train.

## Choice

- Best for: picture-and-action chunk policies by cloning
- Not for: state-only policies
- Instead: `policy.train`
- Costs: cpu on cpu, start 45.0 s, 120.0 s per call (estimate)
- Limits: A two-layer convolution encoder (kernel 5 then 3, stride 2, channels [8, 16], relu) reads images[t] (one camera, or up to 8 as [episode, ste; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['policy.chunks'] guidance
- Evidence (costs, estimate): design estimate, not a live call: two small convolutions on 32 × 32 pictures in NumPy train a few thousand pictures for 60 epochs in about two minutes on one co
- Evidence (limits, row): ops.py OPS['policy.chunks'] params and guidance
- Evidence (instead, row): ops.py OPS['policy.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row policy.chunks: writes out/policy.json

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Zhao et al. (2023), Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ACT)](https://arxiv.org/abs/2304.13705) · Reviewed 2026-12-14 · policy.chunks predicts chunks of future actions from a picture and averages overlapping chunks with temporal ensembling.
  **Limit** · A small convolution network and plain regression, not ACT's transformer and conditional VAE.
- [Chi et al. (2023), Diffusion Policy: Visuomotor Policy Learning via Action Diffusion](https://arxiv.org/abs/2303.04137) · Reviewed 2026-12-14 · The picture-in, action-chunk-out form policy.chunks writes is the form diffusion policies also use.
  **Limit** · No diffusion sampling: one deterministic chunk per picture.
