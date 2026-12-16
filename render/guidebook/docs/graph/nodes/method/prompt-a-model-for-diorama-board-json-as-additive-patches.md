# Prompt a model for diorama board JSON as additive patches

Method · `method:prompt-a-model-for-diorama-board-json-as-additive-patches`

Have a language model lay out a low-poly tile diorama as schema-checked JSON: a scene concept, strong silhouettes, terrain doing composition, open cells left empty, and chat edits returned as patches of changed cells only.

- Source: https://github.com/jasonkneen/tiny-world-builder/blob/9b92e1b86e49275e881cea56f4eeb3d23f8877ce/.codex/skills/tinyworld-lowpoly-world-prompt/SKILL.md
- First published 2026-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/jasonkneen/tiny-world-builder)
- Also called: LLM level layout, tile map generation prompt, world JSON prompting

## When to use

A model generates or edits a grid world from text.

## Decide

Patch by default, replace only on explicit reset; elevation through a height field not scattered rocks; no invented object kinds; batch ranked suggestions and spend them locally.

## Inputs

Grid size and bounds, sparse snapshot of current cells, the output schema and allowed kinds.

## Method

Send gridSize and bounds with a sparse snapshot; ask for a concept then cells; validate and normalize; apply as a patch; for auto-fill request a ranked batch once and consume it over several placements.

## Expected artifact

Valid JSON cells that read as a composed scene.

## Check

Schema validation passes; a stub model is called once for several auto placements.

## Failure clue

Every cell filled (noise), rocks used as mountains, whole board replaced by a small edit.

## Provenance

tiny-world-builder lowpoly-world-prompt and auto-batching skills

## Links

- part of [Tiny World Builder](../repo/jasonkneen--tiny-world-builder.md) (`repo:jasonkneen/tiny-world-builder`): method:prompt-a-model-for-diorama-board-json-as-additive-patches provenance names 'tiny world builder'
- uses [JSON](../format/json.md) (`format:json`): method:prompt-a-model-for-diorama-board-json-as-additive-patches summary names 'json'
