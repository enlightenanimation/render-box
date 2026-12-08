# Sensor stream bit-replay audit

Verifier · `verifier:sensor-stream-bit-replay-audit`

Runs a scripted synthetic sensor scene twice in fresh processes with every clock driven by the frame index, hashes each stream (depth, labels, albedo, lidar, echogram, proprioception) and compares to a manifest from another GPU; reports ULP distance for differing rows.

- Source: https://github.com/markaren/threepp/tree/master/python/examples/probes
- Licence: MIT
- Also called: bit reproducibility, determinism audit, sensor replay, threepp sensor audit

## Links

- part of [threepp](../repo/markaren--threepp.md) (`repo:markaren/threepp`)
- verifies [Bind a rigid-body checkpoint to its replay inputs](../method/bind-a-rigid-body-checkpoint-to-its-replay-inputs.md) (`method:bind-a-rigid-body-checkpoint-to-its-replay-inputs`)
