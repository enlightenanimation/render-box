# Open ocean with Gerstner spectrum, glitter, foam and wake

Method · `method:3d-ultra-realistic-water`

Deep-water Gerstner waves shaded per pixel from analytic derivatives with per-wave footprint fade, Fresnel sky cube plus planar reflections, subsurface crests, HDR sun glitter, Jacobian foam, Kelvin wake, buoyancy and horizon haze.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-ultra-realistic-water/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: Gerstner waves, Kelvin wake, ocean shader, sun glitter

## When to use

An open sea seen by a moving camera with a horizon and sun.

## Decide

Use this mesh module for open ocean; a full-screen analytic plane for mirror-flat waterline views; a height field for small touch pools.

## Inputs

Project THREE instance, sun, sky, ship hull.

## Method

Integrate the ocean module with the project THREE; sum eight Gerstner waves fading each at its pixel footprint; reflect with Schlick F0 0.02 from a periodically refreshed sky cube and a half-res planar pass; add subsurface, glitter, Jacobian foam, Kelvin wake and hull foam; query heights for buoyancy; blend into horizon haze.

## Expected artifact

A three.js ocean scene.

## Check

Runnable checks in the creek recipe; inspect horizon aliasing, glitter path and wake shape at sunset and daylight.

## Failure clue

Shimmering aliasing at distance, foam everywhere, reflections without Fresnel.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-ultra-realistic-water/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-ultra-realistic-water provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:3d-ultra-realistic-water inputs names 'three'
