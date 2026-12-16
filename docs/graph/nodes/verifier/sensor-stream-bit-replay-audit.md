# Sensor stream bit-replay audit

Verifier · `verifier:sensor-stream-bit-replay-audit`

Runs a scripted synthetic sensor scene twice in fresh processes with every clock driven by the frame index, hashes each stream (depth, labels, albedo, lidar, echogram, proprioception) and compares to a manifest from another GPU; reports ULP distance for differing rows.

- Source: https://github.com/markaren/threepp/blob/a03dfd57b94ea25e46f4c853dda41755e9c8906c/python/examples/probes/sensor_audit.py
- Licence: MIT
- Also called: bit reproducibility, determinism audit, sensor replay, threepp sensor audit

## Links

- part of [threepp](../repo/markaren--threepp.md) (`repo:markaren/threepp`): verifier:sensor-stream-bit-replay-audit locator names 'markaren threepp'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- verifies [Bind a rigid-body checkpoint to its replay inputs](../method/bind-a-rigid-body-checkpoint-to-its-replay-inputs.md) (`method:bind-a-rigid-body-checkpoint-to-its-replay-inputs`): its summary: runs the scene twice in fresh processes and compares stream hashes, the replay check docs/methods-simulation-physics.md asks of a bound checkpoint
