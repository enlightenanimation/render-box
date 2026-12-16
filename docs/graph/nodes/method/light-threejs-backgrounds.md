# Build a readable three.js background with directional light and depth

Method · `method:light-threejs-backgrounds`

Compose a real three.js background around a reserved headline area, with a warm upper-right backlight, cooler fill, depth-limited light shafts at reduced resolution, a translucent contrast layer and restrained damped pointer parallax.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/light-threejs-backgrounds/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: light shafts, threejs hero background

## When to use

A cinematic landing background must keep live headings readable.

## Decide

Reserve the headline area first; keep brightest shaft away from thin lettering.

## Inputs

Three.js scene, headline layout.

## Method

Place backlight (normalised direction about (.43,.65,-.72)) and fill; render colour and depth; march sun visibility only to the nearest opaque surface at reduced resolution and upsample with depth awareness; add contrast layer; damp pointer at about 3/s with small camera offsets; reframe for portrait.

## Expected artifact

A lit 3D background behind live text.

## Check

Text contrast stable across the camera move; portrait framing checked.

## Failure clue

Shafts behind thin type; parallax too large.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/light-threejs-backgrounds/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:light-threejs-backgrounds provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:light-threejs-backgrounds inputs names 'three'
