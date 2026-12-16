# Debug differentiable simulation gradients by finite differences first

Method · `method:debug-differentiable-simulation-gradients-by-finite-differences-first`

Shrink the case, compare autodiff with finite differences, and use the pattern of the error to find taping mistakes before touching physics parameters or losses.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/warp-debug-gradients/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: finite difference check, gradient check
- 'gradient check' also names, in rank order: `verifier:finite-difference-gradient-check-for-differentiable-rasterizer`

## When to use

A trained, optimized or calibrated simulation misbehaves and gradients flow through kernels.

## Decide

Measure before hypothesizing; most gradient bugs are clobbered or skipped arrays, not maths.

## Inputs

differentiable program, loss, small reproduction

## Method

Shrink to the smallest failing case; compute finite-difference gradients; compare per parameter; classify the signature (zero, scaled, sign flip, noise); check overwritten arrays, missing requires-grad, double-counted adjoints; fix and re-compare.

## Expected artifact

verified gradient fix

## Check

Autodiff matches finite differences within tolerance.

## Failure clue

Tuning physics knobs for days when the tape reads a clobbered buffer.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/warp-debug-gradients/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:debug-differentiable-simulation-gradients-by-finite-differences-first provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [NVIDIA Warp](../tool/nvidia-warp.md) (`tool:nvidia-warp`): method:debug-differentiable-simulation-gradients-by-finite-differences-first provenance names 'warp'
