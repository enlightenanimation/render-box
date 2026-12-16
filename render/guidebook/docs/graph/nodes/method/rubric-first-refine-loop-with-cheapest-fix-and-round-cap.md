# Refine generations against a written rubric with targeted fixes and a round cap

Method · `method:rubric-first-refine-loop-with-cheapest-fix-and-round-cap`

Turn the brief into checkable pass/fail lines before generating, run the smallest cheap batch, critique each asset against the rubric, route each failed line to the cheapest fix that addresses it, and stop after a clean round or a hard cap.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-refine-loop/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: generation QA loop, refine loop, rubric critique retry

## When to use

A generated output must match a brief and first rolls are not good enough, or a batch came back off-brief.

## Decide

Neither accept the first roll nor reword the whole prompt; diagnose per rubric line and apply the cheapest targeted fix (seed, one phrase, reference, mask edit) before a full regeneration.

## Inputs

Brief, model choice, budget, a critic tool or vision model.

## Method

1 Write rubric lines a viewer can check, never taste words. 2 Generate the smallest batch at the cheapest tier on which every line can still be judged; price it first. 3 Critique all assets in one call with the rubric embedded and a fixed per-asset output shape. 4 Route each fail line to its cheapest fix. 5 Stop when a round is clean; after three rounds without one, or a line failing twice under different fixes, report instead of respinning.

## Expected artifact

Kept assets with a per-asset verdict table and the fixes applied.

## Check

Each kept asset has a recorded pass on every rubric line; the round count is at or under the cap.

## Failure clue

Rubric written after seeing outputs, or verdicts in vague words, so the loop never converges and the budget runs out.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-refine-loop/SKILL.md

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:rubric-first-refine-loop-with-cheapest-fix-and-round-cap provenance names 'scenario labs skills'

## Linked from

- [Compare generation models on one brief with normalized inputs](normalized-model-bake-off-on-one-brief.md) (`method:normalized-model-bake-off-on-one-brief`) uses this
