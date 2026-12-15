# Light a procedural desk interior with coupled window and blinds

Method · `method:light-a-threejs-workspace`

Block the room at real scale, choose sun and camera first, share blind slat spacing and tilt between geometry and an analytic window-visibility function so volumetric beams and their landings change together.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/light-a-threejs-workspace/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: blinds light, interior lighting, volumetric daylight

## When to use

A procedural workspace interior with daylight presets.

## Decide

Leave visible receivers (matte wall, wood top, dark object in beam) to expose errors.

## Inputs

Room layout, window, blinds, sun direction.

## Method

Block desk, window, floor, chair in one coordinate system; give the sill thickness; instance slats; use the same slat parameters in the beam visibility function; seed wood grain along boards; couple lighting presets.

## Expected artifact

A lit three.js workspace.

## Check

Move the blind slowly: beam and its landing change from the same aperture; slide camera sideways and check alignment.

## Failure clue

Beam and floor pattern disagreeing with slat state.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/light-a-threejs-workspace/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:light-a-threejs-workspace provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:light-a-threejs-workspace expected_artifact names 'three'
