# Harbour water with depth-aware reflections, rain rings and boat wakes

Method · `method:3d-harbour-water`

Waterfront water in three.js: reflector with oblique clip plane and depth-aware distortion so pilings meet their reflections, capillary ripples, rain rings, hulls riding the swell, and wakes stored along the actual route.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-harbour-water/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: boat wake, harbour water, rain ripples, reflection water

## When to use

Night harbours, canals or quays, or a game boat whose reflection must slide away from the hull.

## Decide

Share one simulation clock across water, hull and wake; distort reflections by depth so contacts stay attached.

## Inputs

Scene with quay, pilings, signs; boat path; three.js Reflector addon.

## Method

Place water at the scene root covering navigable area; call setTime each frame with the shared clock; after the reflection pass reconstruct depth from the reflected camera to scale distortion; tile periodic slope fields at several scales for capillary ripples; add rain rings; sample heights for hull pose; record stern positions into a fixed trail buffer for the wake.

## Expected artifact

A water surface module and boat/quay integration.

## Check

At water level a piling meets its reflection with no gap; a bright sign breaks into moving facets; the wake follows the path actually taken.

## Failure clue

Reflections detached from contact points, wake trailing straight behind a turning boat, clocks out of sync between hull and water.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-harbour-water/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-harbour-water provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:3d-harbour-water inputs names 'three'
