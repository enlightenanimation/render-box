# Give a flat photo 3D ripples with a depth-warped grid

Method · `method:create-photo-grid-ripples`

Project a triangular lattice through a depth map onto the photo plane and drive image distortion and released dots from one expanding wave on click or tap.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/create-photo-grid-ripples/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: depth photo effect, photo ripple

## When to use

An image needs a 3D-feeling interaction without a 3D model.

## Decide

Keep the image on one rectangular plane; one wave drives both distortion and dots.

## Inputs

Photo, its depth map, WebGL.

## Method

Estimate or supply depth; warp the lattice by depth; ease hover highlight within a radius; on click emit a wave scattering dots and refracting the image with small RGB offset; settle back.

## Expected artifact

An interactive photo grid effect.

## Check

Click a recognisable edge: it bends as dots pass and returns cleanly; test off-centre clicks, repeats, resize.

## Failure clue

Residual distortion after the wave; dots in empty corners.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/create-photo-grid-ripples/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:create-photo-grid-ripples provenance names 'mengto skills'
