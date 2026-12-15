# Water and crystal skill VFX: ray-marched orb, beaded streams, real pools

Method · `method:water-crystal-skill-vfx`

A ray-marched water orb that swells and refracts the scene with an inverted horizon and silver rim; streams as uneven beaded ropes; pools as one flat depth-tested plane cut by a terrain heightfield on a sinh-stretched grid.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/water-crystal-skill-vfx/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: crystal effect, refraction orb, water orb, water vfx

## When to use

A water skill that reads as a teal fill or textured ball.

## Decide

Make the ground a place (heightfield plus one water plane) and the orb a refracting volume.

## Inputs

Project THREE, skill timeline, terrain.

## Method

Ray-march the orb with surface deformation and refraction; draw streams as beaded ropes with drips; cut waterlines with one plane at y=0 depth-tested against terrain; build a stretched grid dense near the action; share clock and composite.

## Expected artifact

Water and crystal effect module and demo.

## Check

Contact strips judged on the skill rubrics; waterlines cut exactly.

## Failure clue

Teal opaque orbs, waterlines floating over rock.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/water-crystal-skill-vfx/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:water-crystal-skill-vfx provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:water-crystal-skill-vfx inputs names 'three'
