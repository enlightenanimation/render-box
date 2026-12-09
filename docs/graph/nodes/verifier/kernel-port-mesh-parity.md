# Mesh parity of an optimised 3D-generation kernel against eager output

Verifier · `verifier:kernel-port-mesh-parity`

Each optimised path (compiled, fast) is compared with the eager reference on the same inputs by chamfer distance (as a fraction of the diagonal), its 99th percentile, and colour L1, with timings per path.

- Source: https://github.com/suvadityamuk/trellis2-cuda/tree/main/bench
- Also called: TRELLIS speedup check, chamfer parity, kernel benchmark

## Links

- part of [trellis2-cuda](../repo/suvadityamuk--trellis2-cuda.md) (`repo:suvadityamuk/trellis2-cuda`)
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`)
