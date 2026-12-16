# Fix a wrong-looking three.js PBR model in a fixed order of four settings

Method · `method:fix-a-three-js-pbr-look-by-environment-colour-space-tone-map-exposure`

Most bad PBR looks in three.js come from no environment map, colour textures tagged linear, no tone mapping, or unadjusted exposure; check them in that order and calibrate with a roughness-by-metalness sphere grid.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/pbr-materials-and-lighting/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: IBL, agx, color management, pmrem, tone mapping
- 'pmrem' also names, in rank order: `method:3d-metal-material`
- 'tone mapping' also names, in rank order: `op:image.tonemap`

## When to use

A model renders washed out, too dark, flat, black metal, or colours differ from Blender or the reference.

## Decide

Set scene.environment before adding lights; base colour and emissive are sRGB, data maps linear; choose AgX, Neutral or ACES and then retune exposure; metalness is 0 or 1 except in masks; keep albedo away from pure black and white; use the physical material only for clearcoat, sheen, transmission.

## Inputs

A lit scene, the model, optional HDR.

## Method

Add PMREM-filtered room or HDR environment; verify texture colour spaces; enable a tone mapper; adjust exposure; compare against a calibration grid sweeping roughness and metalness under the same environment.

## Expected artifact

A scene whose materials match the reference and the calibration grid.

## Check

Metal spheres reflect the environment; textured dielectrics keep their colours under the tone mapper.

## Failure clue

Black metal means no environment; clipped white highlights mean no tone mapping; old encoding properties mean code written before r152/r162.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/pbr-materials-and-lighting/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:fix-a-three-js-pbr-look-by-environment-colour-space-tone-map-exposure provenance names 'nirholas three ws'
- uses [three](../tool/three.md) (`tool:three`): method:fix-a-three-js-pbr-look-by-environment-colour-space-tone-map-exposure summary names 'three'
