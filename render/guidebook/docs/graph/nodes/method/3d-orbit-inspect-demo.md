# Hover lean plus click-to-inspect for a 3D object

Method · `method:3d-orbit-inspect-demo`

Hover leans the camera a few bounded degrees while a raycast hits; click lifts the object onto a second render layer in front of the lens to drag, coast and dolly; the lean freezes whenever a click is possible.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-orbit-inspect-demo/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: object viewer, orbit inspect, product inspect

## When to use

A product, joinery or portfolio piece needs hover orbit and click-to-full-view that do not fight.

## Decide

Move the object (not the camera) for inspect, via a render layer rather than cloning or visibility toggles.

## Inputs

One mesh on a bench in a room scene.

## Method

Damped bounded camera lean gated by raycast hit; on click move the piece to layer 1, render room on layer 0 with a dimming quad between; ease lift in and back home; drag-rotate with inertia, wheel/pinch dolly; close via Esc, click-away or button; pre-draw both light states at load to avoid compile hitches.

## Expected artifact

An interactive three.js inspect viewer.

## Check

Measure CPU per frame and draw calls headless; click during hover lean must hit the target; no hitch on first click.

## Failure clue

Target slides out from under the click, shader compile stall on first inspect.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-orbit-inspect-demo/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-orbit-inspect-demo provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-orbit-inspect-demo expected_artifact names 'three'
