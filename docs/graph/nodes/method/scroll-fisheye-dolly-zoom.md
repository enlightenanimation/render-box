# Scroll-driven fisheye dolly zoom that keeps the subject framed

Method · `method:scroll-fisheye-dolly-zoom`

Rebuild from a saved camera pose each frame, map wheel, pinch and keys to one clamped width control, pull the camera toward the subject while widening, and add a radial barrel distortion anchored on the subject.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/scroll-fisheye-dolly-zoom/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: dolly zoom, fisheye, scroll lens
- 'dolly zoom' also names, in rank order: `method:control-camera-lenses`, `method:direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math`

## When to use

A scroll or pinch camera widening from a normal lens to mild fisheye with the subject locked.

## Decide

Never accumulate wheel deltas into the camera; always recompute from the saved pose.

## Inputs

Base camera pose, subject position, fov.

## Method

Save pose and projected subject; normalise wheel units; ease a 0-1 width; spread = 1 + 0.72w applied to the subject-camera vector and fov; in the final pass sample at a distorted radius around the subject anchor.

## Expected artifact

A lens effect controlled by scroll.

## Check

Run the numeric example check; subject stays at the same screen position across widths.

## Failure clue

Drift after many wheel events, subject leaving the frame.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/scroll-fisheye-dolly-zoom/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:scroll-fisheye-dolly-zoom provenance names 'mengto skills'

## Linked from

- [Analytic assertions for camera and parallax invariants](../verifier/analytic-camera-invariant-assertions.md) (`verifier:analytic-camera-invariant-assertions`) verifies this
