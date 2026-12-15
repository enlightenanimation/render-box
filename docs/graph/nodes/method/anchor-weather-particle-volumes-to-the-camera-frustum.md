# Anchor weather particle volumes to the camera frustum

Method · `method:anchor-weather-particle-volumes-to-the-camera-frustum`

Real-time rain and snow from one fixed particle volume wrapped inside the view frustum, density set by draw range, storms derived from the same rain, and lightning as its own light with distance-timed thunder.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/SCREENSHOTS.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: lightning, threejs rain, threejs snow, weather effect

## When to use

A Three.js scene needs rain, snow, blizzard or storm.

## Decide

One particle system per precipitation type, reused across intensities; no second system for storms.

## Inputs

Camera, particle buffer, wind, intensity.

## Method

Allocate particles once inside a box anchored to the camera frustum and wrap positions as the camera moves. Change density with the draw range, not new buffers. Lean the rain by wind for storms. Flash a dedicated light for lightning and schedule thunder by distance. For snow add depth cues: small irregular flakes, bokeh and shutter trails.

## Expected artifact

Weather that fills the view at any camera position.

## Check

Fly the camera and check no empty regions or popping; compare intensities.

## Failure clue

Oversized round flakes, streaky rain, or a visibly bounded box of particles.

## Provenance

mengto/skills agent-skills/web-design/{threejs-weather,render-depth-snow,rain-on-controls}/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:anchor-weather-particle-volumes-to-the-camera-frustum provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:anchor-weather-particle-volumes-to-the-camera-frustum trigger names 'three'
