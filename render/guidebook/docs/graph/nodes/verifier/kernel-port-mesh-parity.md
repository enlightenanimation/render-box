# Mesh parity of an optimised 3D-generation kernel against eager output

Verifier · `verifier:kernel-port-mesh-parity`

Each optimised path (compiled, fast) is compared with the eager reference on the same inputs by chamfer distance (as a fraction of the diagonal), its 99th percentile, and colour L1, with timings per path.

- Source: https://github.com/suvadityamuk/trellis2-cuda/blob/2c074091215661b24ad5985c5dbb21d4e395e30f/tools/compare_glb.py
- Also called: TRELLIS speedup check, chamfer parity, kernel benchmark
- 'kernel benchmark' also names, in rank order: `project:kernelbench`

## Links

- part of [trellis2-cuda](../repo/suvadityamuk--trellis2-cuda.md) (`repo:suvadityamuk/trellis2-cuda`): verifier:kernel-port-mesh-parity locator names 'suvadityamuk trellis2 cuda'
