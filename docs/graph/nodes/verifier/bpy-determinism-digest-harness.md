# Blender build determinism digest with golden files per bpy version

Verifier · `verifier:bpy-determinism-digest-harness`

Each test case builds geometry in an empty Blender scene; the harness hashes world placement, vertices, faces, edges and named attributes exactly (names ignored) plus any returned value, and compares with golden digests per bpy version.

- Source: https://github.com/sandflow-ai/sand3d/blob/07f0e41d9c1cba1edd36e9cd4c76e27f11541e5d/tests/harness.py
- Also called: bpy hash, determinism test, golden digest, procedural geometry regression
- 'determinism test' also names, in rank order: `verifier:native-and-wasm-determinism-check`, `verifier:same-t-same-picture-engine-suite`

## Links

- alternative to [measure.replay](../op/measure.replay.md) (`op:measure.replay`): both prove a build replays; this one hashes Blender geometry exactly against stored golden digests
- part of [Sand3D](../repo/sandflow-ai--sand3d.md) (`repo:sandflow-ai/sand3d`): verifier:bpy-determinism-digest-harness locator names 'sandflow ai sand3d'
- requires [blender](../tool/blender.md) (`tool:blender`): verifier:bpy-determinism-digest-harness summary names 'blender'
