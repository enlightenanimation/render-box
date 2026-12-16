# Run a generative agent town with scored memory and action menus

Method · `method:run-a-generative-agent-town-with-scored-memory-and-action-menus`

Simulate characters in a small world with prompts for world design (feasibility first), per-turn dialogue, memory scoring (importance, valence, intensity), reflection, diaries and decisions chosen from an explicit action menu.

- Source: https://github.com/tensor2023/openpixel-rpg/tree/12e6feddcea5b4b2283826ec135ec07e6ee7ea50
- First published 2026-05-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/tensor2023/OpenPixel-RPG)
- Also called: agent social simulation, generative agents, memory importance, reflection

## When to use

Populating a game world with believable autonomous characters.

## Decide

Choose actions from a fixed menu; personality colours speech without every line showing it.

## Inputs

World design JSON, character profiles, perception, memories.

## Method

Design the world as JSON with a feasibility verdict; each tick perceive, retrieve relevant memories and choose an action from the menu; generate dialogue one line at a time; score new memories; periodically reflect and write diaries.

## Expected artifact

World state and logs per tick.

## Check

Outputs parse as JSON; actions come from the menu; few repeated actions.

## Failure clue

Characters restating their persona every line; free-text actions outside the menu.

## Provenance

tensor2023/openpixel-rpg GeoPixel/server/configs/prompts/, GeoPixel/orchestrator/prompts/design-world.md

## Links

- part of [OpenPixel-RPG](../repo/tensor2023--openpixel-rpg.md) (`repo:tensor2023/openpixel-rpg`): method:run-a-generative-agent-town-with-scored-memory-and-action-menus provenance names 'tensor2023 openpixel rpg'
