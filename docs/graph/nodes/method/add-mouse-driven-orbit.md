# Add damped mouse-driven orbit and parallax to a three.js hero

Method · `method:add-mouse-driven-orbit`

Damp one pointer target and split it across a shallow camera arc, look-at shift and smaller object rotations, returning to centre on leave and keeping the authored pose on touch.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/add-mouse-driven-orbit/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: mouse parallax, pointer orbit

## When to use

A passive cinematic 3D hero should respond to the pointer without OrbitControls.

## Decide

Use OrbitControls only when users must inspect; passive orbit never requires touch dragging.

## Inputs

Three.js scene, camera, centre pose per breakpoint.

## Method

Build centre pose per breakpoint; damp normalised pointer target; distribute across camera translation, look-at and object rotation; reset on pointerleave; recompute aspect via ResizeObserver; share one frame loop.

## Expected artifact

A pointer-responsive hero.

## Check

Verify both extreme pointer poses at each breakpoint keep subject framed.

## Failure clue

Layout reads inside pointer handlers; jitter from undamped input.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/add-mouse-driven-orbit/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:add-mouse-driven-orbit provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:add-mouse-driven-orbit inputs names 'three'
