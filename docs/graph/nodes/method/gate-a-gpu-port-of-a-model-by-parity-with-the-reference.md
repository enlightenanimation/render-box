# Gate a GPU port of a model by parity with the reference runner

Method · `method:gate-a-gpu-port-of-a-model-by-parity-with-the-reference`

When porting a model (e.g. frame interpolation) to WebGPU or native GPU code, run the original PyTorch code on hashed fixed inputs, commit its outputs, and require the port to match them, then compare quality on licensed datasets.

- Source: https://github.com/monzikwastaken/framegen/blob/237337e572b5d40084c2504a407be3d1cd0c7c76/benchmarks/vfi-shootout/README.md
- First published 2026-07-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/MONZikWasTaken/Framegen)
- Also called: model port verification, parity test, rife webgpu
- 'model port verification' also names, in rank order: `method:port-a-model-with-layer-by-layer-parity-fixtures`
- 'parity test' also names, in rank order: `verifier:latent-parity-against-research-code`

## When to use

A model is reimplemented in another runtime and its output must be shown to be the same model.

## Decide

Prove identity first (parity on fixed frames), then quality (midpoint shootout), then speed, as separate claims.

## Inputs

Reference repository at a clean commit, checkpoint, fixed input frame pairs, the port.

## Method

Run the reference on fixed inputs and save expected outputs. Run the port on the same inputs and compare per pixel within a tolerance. Record SHA-256 of inputs, weights, runner and harness. For quality, score midpoints against ground truth on Middlebury or SNU-FILM; for timing, report median, p95 and variation over repeats on a recorded adapter.

## Expected artifact

Parity report plus a shootout table with hashes of every input.

## Check

Port output within tolerance of reference output; reference repo clean and hashed.

## Failure clue

Parity drifts only at edges: padding or resize differs from reference; non-comparable timings: adapter or browser changed between scenes.

## Provenance

https://github.com/monzikwastaken/framegen/tree/main/benchmarks/vfi-shootout https://github.com/monzikwastaken/framegen/tree/main/crates/framegen-native/tests

## Links

- part of [Framegen](../repo/monzikwastaken--framegen.md) (`repo:monzikwastaken/framegen`): method:gate-a-gpu-port-of-a-model-by-parity-with-the-reference summary names 'frame interpolation'

## Linked from

- [VFI midpoint shootout](../verifier/vfi-midpoint-shootout.md) (`verifier:vfi-midpoint-shootout`) verifies this
