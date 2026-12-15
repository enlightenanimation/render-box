# Photographic lenses, sensor fit and depth-aware focus in three.js

Method · `method:control-camera-lenses`

Separate pose, focal length, focus distance and aperture; compute fov from a sensor gate; track a subject for focus; gather depth-of-field blur by signed radius while rejecting background bleed over sharp foreground edges.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/control-camera-lenses/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: depth of field, dolly zoom, focal length, sensor gate
- 'depth of field' also names, in rank order: `style:photoreal-3d`
- 'dolly zoom' also names, in rank order: `method:direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math`, `method:scroll-fisheye-dolly-zoom`

## When to use

Lens selectors, dolly or zoom shots, eye focus or sharp deterministic film exports.

## Decide

A dolly moves the camera and changes relative sizes; a zoom at a fixed position only crops.

## Inputs

Sensor width and aspect, focal lengths, focus target.

## Method

Define the gate (e.g. 36 mm wide 16:9); set vertical fov = 2 atan(h / 2f); choose a gate-fit policy for portrait; track focus on the subject; blur per pixel by signed circle of confusion, rejecting farther samples across sharp near edges; disable blur for deterministic exports when required.

## Expected artifact

A lens-controlled camera and DOF pass.

## Check

Switch 24 to 58 mm without moving: perspective alignment holds while framing crops; no halo of background over sharp foreground.

## Failure clue

Zoom changing perspective, background bleeding over in-focus twigs.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/control-camera-lenses/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:control-camera-lenses provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/control-camera-lenses/demo/index.html names 'three'
