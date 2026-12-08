# Blender build determinism digest with golden files per bpy version

Verifier · `verifier:bpy-determinism-digest-harness`

Each test case builds geometry in an empty Blender scene; the harness hashes world placement, vertices, faces, edges and named attributes exactly (names ignored) plus any returned value, and compares with golden digests per bpy version.

- Source: https://github.com/sandflow-ai/sand3d/tree/main/tests
- Also called: bpy hash, determinism test, golden digest, procedural geometry regression

## Links

- alternative to [measure.replay](../op/measure.replay.md) (`op:measure.replay`): both prove a build replays; this one hashes Blender geometry exactly against stored golden digests
- part of [Sand3D](../repo/sandflow-ai--sand3d.md) (`repo:sandflow-ai/sand3d`)
- requires [blender](../tool/blender.md) (`tool:blender`)
