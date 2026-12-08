# measure.replay

Render Box operation · `op:measure.replay`

Checks that a call replays: record and rerun are two records of the same call, the first and a second run of it with nothing cached (each a run.json, render.run.v1, or a call record, render.result.v2, saved as a file).

- Status: offered
- State: reads
- Also called: measure.replay

## Linked from

- [Replay recorded agent sessions as keyless regression tests](../method/replay-recorded-agent-sessions-as-keyless-regression-tests.md) (`method:replay-recorded-agent-sessions-as-keyless-regression-tests`) alternative to this
- [Play a browser game headless with fixed time, seed and an input log](../method/seeded-scripted-headless-run-of-a-browser-game.md) (`method:seeded-scripted-headless-run-of-a-browser-game`) uses this
- [Blender build determinism digest with golden files per bpy version](../verifier/bpy-determinism-digest-harness.md) (`verifier:bpy-determinism-digest-harness`) alternative to this
- [Exact deterministic physics checkpoint reference](../verifier/exact-deterministic-physics-checkpoint-reference.md) (`verifier:exact-deterministic-physics-checkpoint-reference`) alternative to this
