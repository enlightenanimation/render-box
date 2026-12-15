# Autotune a kernel launch against its fixed-launch baseline

Method · `method:autotune-a-kernel-launch-against-its-fixed-launch-baseline`

Keep the hand-fixed launch as a baseline and add an autotuned launch that searches occupancy or full tile configurations, accepting it only when it is correct and faster.

- Source: https://github.com/NVIDIA/skills/blob/506c82413bc353c275d04dd4688d7f9ea2c242a4/skills/tilegym-cutile-autotuning/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: kernel autotuning, occupancy search, tile config search

## When to use

A GPU kernel launch uses hard-coded tile sizes or occupancy.

## Decide

Search occupancy only for memory-bound kernels (RMSNorm); full tile search for compute-bound ones (matmul); handle in-place buffers specially (RoPE split buffer).

## Inputs

Kernel, representative shapes, the fixed launch.

## Method

Write fixed and autotuned launch side by side; define the search space; benchmark both on the same shapes; check outputs equal; keep the winner per shape.

## Expected artifact

Autotuned launch module with a recorded best config per shape.

## Check

Autotuned output equals fixed output; median time is lower on target shapes.

## Failure clue

In-place kernels corrupted by repeated trial runs during the search.

## Provenance

NVIDIA/skills skills/tilegym-cutile-autotuning/assets/examples @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:autotune-a-kernel-launch-against-its-fixed-launch-baseline provenance names 'nvidia skills'
