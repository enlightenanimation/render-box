# Ring the camera with a polar-grid heightfield landscape

Method · `method:ring-the-camera-with-a-polar-grid-heightfield-landscape`

Build a quiet real-time landscape behind a subject from a noise heightfield on a polar grid centred on the camera, so detail follows the lens, coloured by slope and moisture, with vertex-shader grass.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/threejs-landscape/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: instanced grass, polar grid, procedural landscape, threejs terrain

## When to use

A hero scene needs a live landscape backdrop that stays cheap and calm.

## Decide

Spend vertices near the lens with a polar grid; colour by terrain attributes, not textures.

## Inputs

Noise functions, camera, palette.

## Method

Lay a polar grid around the camera. Warp the noise domain before summing octaves. Colour ground from slope and a moisture field. Shape grass ribbons entirely in the vertex shader, instanced. Scatter stones by the same fields.

## Expected artifact

A landscape that looks detailed near the camera and cheap far away.

## Check

Check frame time and look for faceting near the lens.

## Failure clue

Visible grid rings, uniform texture-like colour.

## Provenance

mengto/skills agent-skills/web-design/threejs-landscape/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:ring-the-camera-with-a-polar-grid-heightfield-landscape provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/web-design/threejs-landscape/SKILL.md names 'three'
