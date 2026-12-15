# Rig 2.5D characters with IK gaits and grip checks in eight facings

Method · `method:rig-2-5d-characters-with-ik-gaits-and-grip-checks-in-eight-facings`

Define the skeleton as data, drive gaits with planted feet and an exported ground speed, author actions with beats and events, hold items through palm grips, and export eight facings with an automatic motion and grip check.

- Source: https://github.com/leduardo99/diorama/blob/37324f92d0916ef6d5cf9ad272a89182a7b8a3f1/.agents/skills/diorama-rig/SKILL.md
- First published 2026-10-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/leduardo99/diorama)
- Also called: 8 direction sprite, character rig sprite, grip check, procedural gait, root motion
- '8 direction sprite' also names, in rank order: `method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec`, `method:turn-one-sdf-model-into-consistent-multi-direction-pixel-sprites`, `method:complete-a-sprite-direction-by-masked-side-panel-inpainting`
- 'root motion' also names, in rank order: `method:extract-root-motion-from-an-animation-clip`

## When to use

A character or creature must walk, idle and act in a 2.5D game.

## Decide

The engine owns mechanics (IK, foot planting, layout, checks); you own body plan, timing and skin.

## Inputs

Body plan, clips needed, held items, theme.

## Method

Pick or write a skeleton; build gaits with planted feet and ground speed; author idle and actions with anticipation, holds and events; write the skin against the quality bar; attach held items through grip contexts; export eight facings; read the motion and grip blocks of inspect (bone drift, foot slide, loop gap, grip gap, wrist limit) and fix each warning.

## Expected artifact

Character sheets per clip with atlas manifest of clips, events, sockets and root motion.

## Check

Motion warnings empty, loops closed, grip errors empty, every facing non-empty and unclipped.

## Failure clue

Foot sliding against ground speed, open hand holding an item, a facing that drew nothing.

## Provenance

leduardo99/diorama .agents/skills/diorama-rig/SKILL.md, docs/guides/rig

## Links

- part of [diorama](../repo/leduardo99--diorama.md) (`repo:leduardo99/diorama`): method:rig-2-5d-characters-with-ik-gaits-and-grip-checks-in-eight-facings provenance names 'leduardo99 diorama'
- uses [JSON](../format/json.md) (`format:json`): read in leduardo99/diorama at 37324f92d091: docs/guides/rig/01-skeletons-and-creatures.md names 'json'
- uses [PNG](../format/png.md) (`format:png`): read in leduardo99/diorama at 37324f92d091: docs/guides/rig/02-gaits-and-clips.md names 'png'

## Linked from

- [Sprite sheet inspect and contact-sheet ladder](../verifier/sprite-sheet-inspect-and-contact-sheet-ladder.md) (`verifier:sprite-sheet-inspect-and-contact-sheet-ladder`) verifies this
