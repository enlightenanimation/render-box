# Lock a delivery contract with explicit frame counts

Method · `method:lock-a-delivery-contract-with-explicit-frame-counts`

Before finishing a 3D film, write down dimensions, rational frame rate, inclusive bounds, frame count as rate times duration, colour transforms, codec and audio, and never stretch a short render to fill the shot.

- Source: https://github.com/remi-kailli/blender-procedural-animation-skill/blob/c17e674fa5e35ed547504888948fd3b22797a6e3/README.md
- First published 2026-12-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/remi-kailli/blender-procedural-animation-skill)
- Also called: delivery spec, finishing

## When to use

Approved shots are assembled, composited, mixed and delivered.

## Decide

Fix the technical contract first; finishing never changes animation or look silently.

## Inputs

Approved shot versions, delivery spec, available encoders.

## Method

Record canvas, pixel aspect, frame range, handles, timecode, working and display transforms, container/codec/pixel format, sample rate; assemble; verify durations and counts; deliver with handoff.

## Expected artifact

A delivery file matching its written contract.

## Check

Probe the output: frame count, rate, duration, colour tags and loudness match the contract.

## Failure clue

A 5 s shot delivered with fewer than 120 frames at 24 fps, or a render time-stretched to fit.

## Provenance

https://github.com/remi-kailli/blender-procedural-animation-skill skills/three-d-finishing/SKILL.md

## Links

- part of [blender-procedural-animation-skill](../repo/remi-kailli--blender-procedural-animation-skill.md) (`repo:remi-kailli/blender-procedural-animation-skill`): method:lock-a-delivery-contract-with-explicit-frame-counts provenance names 'remi kailli blender procedural animation skill'
