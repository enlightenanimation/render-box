# Hold one look across generations by climbing the consistency ladder

Method · `method:climb-the-consistency-ladder-from-prompt-baseline-to-trained-model`

Keep a character, product or style consistent by escalating what you feed the model, in rising durability: baseline-plus-delta prompt, reference images, style reference, control map, reference-to-video, then a trained model; seeds do not solve it.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-consistency/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: character consistency, same character across scenes, style consistency
- 'character consistency' also names, in rank order: `method:carry-continuity-locks-from-visual-settings-into-every-prompt`, `method:chain-image-references-for-consistent-generated-characters-and-props`

## When to use

A variant must look exactly like an earlier one except for one change, or a set must share one identity or style.

## Decide

Pick the lowest rung that holds the property at risk (identity, layout, style, motion); move to training only when references stop scaling.

## Inputs

Approved baseline asset, references, optional control map or trained model.

## Method

Always write a baseline prompt and change only the delta; add references for identity and world; style reference for rendering style; a detected control map when layout must not move; reference-to-video for motion; train a model when many assets must share the look.

## Expected artifact

A set of assets sharing the protected property.

## Check

Side-by-side against the baseline: the protected property matches; only the delta differs.

## Failure clue

Agent reuses a seed and changes the prompt, and identity drifts anyway.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-consistency/SKILL.md

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:climb-the-consistency-ladder-from-prompt-baseline-to-trained-model provenance names 'scenario labs skills'
