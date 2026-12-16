# Port a GPU kernel between tile DSLs from paired examples

Method · `method:port-a-gpu-kernel-between-tile-dsls-from-paired-examples`

Translate a tile-based GPU kernel (cuTile Python to Triton or Julia) by working from paired before/after examples of growing difficulty, then check numerics against the source kernel.

- Source: https://github.com/NVIDIA/skills/blob/506c82413bc353c275d04dd4688d7f9ea2c242a4/skills/tilegym-converting-cutile-to-triton/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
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

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:port-a-gpu-kernel-between-tile-dsls-from-paired-examples provenance names 'nvidia skills'
