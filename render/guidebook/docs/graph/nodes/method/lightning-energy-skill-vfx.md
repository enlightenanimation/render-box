# Lightning energy skill VFX: stepped leaders, storm orb, shared composite

Method · `method:lightning-energy-skill-vfx`

Lightning as trees of strips with fine white cores in violet glow that reach out as stepped leaders, flare on connection and fade through afterglow, one discharge at a time; a churning storm-cloud orb with plasma arcs; one ACES composite, eased beats and shader warm-up.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/lightning-energy-skill-vfx/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: energy orb, lightning vfx, plasma arcs, stepped leader

## When to use

Close-combat energy skill effects that must read as lightning without being blinding.

## Decide

Keep halo colours away from ACES clipping and limit flashes; ease every value a beat sets.

## Inputs

Project THREE, skill beat timeline.

## Method

Generate branching strip trees; animate leader stepping, connection flare and afterglow; build the orb surface and arcs; composite with one ACES pass, grain and vignette; pass orb radius and pressure through easing; warm up shaders against the colour target.

## Expected artifact

Lightning effect module and demo.

## Check

Contact strips scored on the skill rubrics; no frame-time hitches on first use.

## Failure clue

Near-white halos from ACES clipping, snapping orb size on beats, 44-71 ms first-use compile hitches.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/lightning-energy-skill-vfx/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:lightning-energy-skill-vfx provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:lightning-energy-skill-vfx inputs names 'three'
