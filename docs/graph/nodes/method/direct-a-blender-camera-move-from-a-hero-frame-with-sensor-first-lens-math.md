# Direct a Blender camera move from a hero frame with sensor-first lens math

Method · `method:direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math`

Pick the hero frame first, set sensor width before focal length, choose distance for depth ratio then lens for framing, separate camera position, aim and focus rigs, time moves in seconds, block stepped, spline in layers, offset starts by 3-8 frames and hold the hero 0.5-2 s.

- Source: https://github.com/disturbedmediagroup/claude-animation-skill/blob/f7db48fb1ff26da363f0f3359834bf2d35915e32/SKILL.md
- First published 2026-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/DisturbedMediaGroup/claude-animation-skill)
- Also called: camera moves, dolly zoom, product animation
- 'dolly zoom' also names, in rank order: `method:control-camera-lenses`, `method:scroll-fisheye-dolly-zoom`

## When to use

Product, hero, turntable, reveal or dolly-zoom animation in Blender via bpy.

## Decide

Design backward from the hero frame; no camera overshoot; rigid products never squash.

## Inputs

Product model, target aspect ratios, frame rate.

## Method

Hero frame, lens and distance, beat timeline in seconds, stepped blocking, auto-clamped splines layer by layer (camera, subject, attachments, lights and focus), offsets and overlap, then a checklist and playblast at speed in every delivery aspect.

## Expected artifact

A keyed camera rig and shot reading at speed in each aspect.

## Check

Playblast at final fps and aspect; check camera settle under about half a degree and the hero hold present.

## Failure clue

Floaty or mechanical move, subject tangent in 9:16, everything starting on the same frame.

## Provenance

https://github.com/disturbedmediagroup/claude-animation-skill SKILL.md

## Links

- part of [claude-animation-skill](../repo/disturbedmediagroup--claude-animation-skill.md) (`repo:disturbedmediagroup/claude-animation-skill`): method:direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math provenance names 'disturbedmediagroup claude animation skill'
- uses [blender](../tool/blender.md) (`tool:blender`): method:direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math trigger names 'blender'
