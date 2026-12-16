# Native and WebAssembly determinism check

Verifier · `verifier:native-and-wasm-determinism-check`

Runs the same physics or voxel simulation natively and in WebAssembly (or repeated runs) and compares state hashes step by step to prove bit-identical results.

- Source: https://github.com/avianphysics/avian/blob/85e38751db4028363d02c683a8905da41f4edbaf/src/tests/determinism_2d.rs
- Also called: cross-platform physics, determinism test, wasm determinism
- 'determinism test' also names, in rank order: `verifier:bpy-determinism-digest-harness`, `verifier:same-t-same-picture-engine-suite`

## Links

- part of [Avian](../repo/avianphysics--avian.md) (`repo:avianphysics/avian`): read in avianphysics/avian at 85e38751db40: src/tests/determinism_2d.rs, src/tests/mod.rs
- part of [ThreeRT](../repo/meshy-dev--threert.md) (`repo:meshy-dev/threert`): read in meshy-dev/threert at 127d7a4ab563: renderer/examples/physics_bits.rs, renderer/examples/physics_fuzz.rs, renderer/examples/physics_scene.rs and 2 more
