# policy.export

Render Box operation · `op:policy.export`

Exports a trained policy for a robot and checks the export before it leaves simulation (CPU, ONNX Runtime).

- Source: ops.py (OPS['policy.export'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: export policy to onnx, policy deployment check, policy.export, sim to real export, 策略导出

## Guidance

Exports a trained policy for a robot and checks the export before it leaves simulation (CPU, ONNX Runtime). policy is rl.train's or policy.train's out/policy.json (mlp or linear) and weights its out/weights.npz. Writes out/policy.onnx (opset 13: input obs [batch, n] float32 in the policy's observation order, output action [batch, act_dim]; normalisation, the tanh layers and act_scale are inside the graph, so the robot's code feeds raw observations), then loads it in ONNX Runtime and compares it with the policy itself on samples (1,024) observations drawn around the policy's normalisation (seed) or on observations, an .npz obs [N, n] recorded by env.rollout. Blockers: the largest difference within tolerance (1e-4) times the largest action scale, every action finite and inside its scale, the same input twice giving the same answer; a warning: one observation's 99th-percentile answer time (timing_calls, 1,000) inside one control period at control_hz (50). Writes out/export.json (names, shapes, the file's hash, the differences and times), out/metrics.json (studio.report.v1) and out/report.json. Before a robot: env.rollout with randomize for the policy's survival over the parameter ranges, then this export. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for exporting a trained policy to ONNX, checked. Not for training: use policy.train.

## Choice

- Best for: exporting a trained policy to ONNX, checked
- Not for: training
- Instead: `policy.train`
- Costs: cpu on cpu, start 45.0 s, 3.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['policy.export'] guidance
- Evidence (costs, estimate): design estimate, not a live call: the graph is a few kilobytes written in Python, ONNX Runtime answers a thousand observations of a small network in millisecond
- Evidence (limits, row): ops.py OPS['policy.export'] params and guidance
- Evidence (instead, row): ops.py OPS['policy.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row policy.export: writes out/export.json
- uses [onnx](../format/onnx.md) (`format:onnx`): ops.py row policy.export: writes out/policy.onnx
- uses [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`): ops.py row policy.export: its guidance names ONNX Runtime

## Linked from

- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ONNX intermediate representation specification (onnx.ai)](https://onnx.ai/onnx/repo-docs/IR.html) · Reviewed 2026-12-14 · The ModelProto, GraphProto, NodeProto and TensorProto fields policy.export writes by hand, at opset 13.
  **Limit** · The specification fixes the file's form; it says nothing of whether a policy transfers to hardware, which is env.rollout's randomized survival.
- [Tobin, Fong, Ray, Schneider, Zaremba and Abbeel, Domain randomization for transferring deep neural networks from simulation to the real world (2017)](https://arxiv.org/abs/1703.06907) · Reviewed 2026-12-14 · The sim-to-real recipe policy.export closes: randomized training and evaluation in simulation, then an exported network checked against the trained one before deployment.
  **Limit** · Timing on the render machine is not timing on a robot's computer; the 99th percentile is a warning for that reason.
