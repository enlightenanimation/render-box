# Port a GPU kernel between tile DSLs from paired examples

Method · `method:port-a-gpu-kernel-between-tile-dsls-from-paired-examples`

Translate a tile-based GPU kernel (cuTile Python to Triton or Julia) by working from paired before/after examples of growing difficulty, then check numerics against the source kernel.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/tilegym-converting-cutile-to-triton/examples/
- Also called: TileGym, cuTile to Julia, cuTile to Triton, kernel porting

## When to use

A kernel exists in one tile DSL and is needed in another backend.

## Decide

Pick the closest paired example (vector add, softmax, layernorm, matmul, attention) and mirror its mapping of tiles, loads, reductions and launch grid.

## Inputs

Source kernel, its reference outputs, the paired example set.

## Method

Read the closest pair; map tile shapes, index arithmetic, masks and reductions; write the target kernel; run both on the same inputs; compare within tolerance; then time.

## Expected artifact

Target-DSL kernel file with a launch wrapper.

## Check

Outputs match the source kernel within dtype tolerance across shapes including non-multiples of the tile size.

## Failure clue

Edge tiles unmasked; reduction order changed so low-precision results drift.

## Provenance

NVIDIA/skills skills/tilegym-converting-cutile-to-triton/examples and -to-julia/examples @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- uses [Numerical correctness plus speedup gate](../verifier/kernelbench-correctness.md) (`verifier:kernelbench-correctness`)
