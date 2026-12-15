# Port a shader demo through a numpy reference and unit conversion

Method · `method:port-a-shader-demo-through-a-numpy-reference-and-unit-conversion`

Run the original GLSL multipass demo in float32 numpy to steady state and look at it, convert every per-frame and per-pixel constant into rates and engine units instead of reinterpreting it, and accept the port when field statistics match.

- Source: https://github.com/amyangxyz/reze-design/blob/7a642f08a8beaba11cedb34212ef9b9386a7df9b/.claude/skills/shadertoy-port/harness.py
- First published 2026-07-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/AmyangXYZ/reze-design)
- Also called: GLSL to WGSL, faithful shader port, shadertoy port

## When to use

Bringing a Shadertoy or other GLSL multipass effect into an engine (WGSL, Blender, another renderer) without a headless GPU.

## Decide

Convert units, do not reinterpret intent; simulate at the reference's own resolution.

## Inputs

Shader source with buffer order, reference resolution.

## Method

Port each buffer as one array function with clamp-to-edge bilinear and GLSL-matching hashes; respect A->B->C->D per-frame read order; run hundreds of frames and log mean/max of each field until level; convert x*=k per frame to exp(-r*dt), per-frame increments to rates, and increments into per-frame velocities as accelerations (both 60s); save fields as .npy for fast re-renders.

## Expected artifact

Reference PNGs and field statistics, then the engine port.

## Check

Port's steady-state mean/max per field (e.g. mean|v|) match the numpy reference; side-by-side pictures agree.

## Failure clue

A port that animates but is 60x too slack because an acceleration was converted as a velocity.

## Provenance

amyangxyz/reze-design .claude/skills/shadertoy-port/SKILL.md and harness.py

## Links

- part of [Reze Design](../repo/amyangxyz--reze-design.md) (`repo:amyangxyz/reze-design`): method:port-a-shader-demo-through-a-numpy-reference-and-unit-conversion provenance names 'amyangxyz reze design'
- uses [numpy](../tool/numpy.md) (`tool:numpy`): method:port-a-shader-demo-through-a-numpy-reference-and-unit-conversion summary names 'numpy'
