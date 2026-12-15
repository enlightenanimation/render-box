# Author real-time VFX in five beats with depth-softened particles

Method · `method:author-realtime-vfx-in-five-beats-with-depth-softened-particles`

Game VFX recipe: choreograph anticipation-to-dissipation beats, vary 3D silhouettes away from circles, soften particles against a depth texture, use NaN-safe shaders, procedural noise and flowmap atlases, and selective HDR bloom with optical post passes.

- Source: https://github.com/majidmanzarpour/threejs-game-skills/blob/8cbda8bbfeb9b47b4c683bc32edb9bf04e3e16e2/skills/threejs-aaa-vfx-builder/SKILL.md
- First published 2026-06-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/majidmanzarpour/threejs-game-skills)
- Also called: five beat vfx, soft particles, threejs vfx

## When to use

A browser game effect (spell, slash, explosion, shield) looks flat or cheap.

## Decide

Prefer bold non-circular shapes and disciplined timing over particle count; zero allocation per frame.

## Inputs

Effect brief, scene depth texture, bloom pipeline.

## Method

1) Plan the beats. 2) Pick topology per beat. 3) Render a two-pass depth texture and fade particles by depth. 4) Bake noise and flowmap atlases. 5) Add trails, shockwave or heat-haze post. 6) Clamp shader math to avoid NaN bloom blackouts.

## Expected artifact

Effect module with shaders and atlases.

## Check

Filmstrip of the beats reads clearly; no bloom blackout frames; frame time within budget.

## Failure clue

Hard particle edges where they meet geometry; black screen from NaN in HDR bloom.

## Provenance

https://github.com/majidmanzarpour/threejs-game-skills/blob/8cbda8bbfeb9b47b4c683bc32edb9bf04e3e16e2/skills/threejs-aaa-vfx-builder/SKILL.md

## Links

- part of [threejs-game-skills](../repo/majidmanzarpour--threejs-game-skills.md) (`repo:majidmanzarpour/threejs-game-skills`): method:author-realtime-vfx-in-five-beats-with-depth-softened-particles provenance names 'majidmanzarpour threejs game skills'
- uses [three](../tool/three.md) (`tool:three`): read in majidmanzarpour/threejs-game-skills at 8cbda8bbfeb9: skills/threejs-aaa-vfx-builder/SKILL.md names 'three'
