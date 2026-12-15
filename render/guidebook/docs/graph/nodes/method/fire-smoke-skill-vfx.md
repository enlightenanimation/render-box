# Fire and smoke skill VFX as one visual language

Method · `method:fire-smoke-skill-vfx`

Ray-marched flame volumes whose turbulence accelerates with buoyancy, a temperature ramp from white core to red tips, walls broken into separate tongues, smoke and embers, composited with tuned bloom and a flash limiter.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/fire-smoke-skill-vfx/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: fire vfx, flame shader, smoke effect, spell vfx

## When to use

A game fire skill whose flames read as orange fog or cones.

## Decide

March volumes with buoyant turbulence, not scrolling textures; reuse the shared clock and composite of sibling effects.

## Inputs

Project THREE instance, skill timeline, scene.

## Method

Integrate the fire module; set seeds and march steps; build held, thrown, burning and aftermath stages; ramp colour by temperature; break walls into clumps; add smoke and embers; bloom with a high threshold; limit flashes.

## Expected artifact

A fire effect module and demo.

## Check

Contact strips at fixed time steps judged against the readability and art rubrics.

## Failure clue

Fog-like orange blobs, uniform wall of fire, bloom washing out the core.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/fire-smoke-skill-vfx/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:fire-smoke-skill-vfx provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:fire-smoke-skill-vfx inputs names 'three'
