# Exact deterministic physics checkpoint reference

Verifier · `verifier:exact-deterministic-physics-checkpoint-reference`

A stored reference holds per-body position, rotation, velocity, mass, inertia and contact state at chosen ticks for seeded jitter profiles; reruns must match exactly (tolerance 0) on the same machine and across machines, including the final stage.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/scripts/tests/fixtures/deterministic-physics-reference.json
- Also called: bitwise repeatability, deterministic physics, replay checkpoint

## Links

- alternative to [Bind a rigid-body checkpoint to its replay inputs](../method/bind-a-rigid-body-checkpoint-to-its-replay-inputs.md) (`method:bind-a-rigid-body-checkpoint-to-its-replay-inputs`): checks the checkpoints against a stored exact reference across machines
- alternative to [measure.replay](../op/measure.replay.md) (`op:measure.replay`): a committed exact numeric reference rather than a rerun-and-compare op
- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`)
