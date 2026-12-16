# Split a chapter across small fresh workers on the cheapest adequate model

Method · `method:split-a-chapter-across-small-fresh-workers-on-the-cheapest-adequate-model`

A coordinator gives each production step to a new subagent that reads only its files, on the model and effort set for that step, instead of one ever-growing context.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/core/team.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: cost-aware agent team, model routing per step, subagent per step

## When to use

A long production loop where one agent's context grows and long idle waits make it expire and be re-sent.

## Decide

Pay for context once per step; pick the cheapest model that does each step well and pass model and effort explicitly.

## Inputs

Per-step model settings in the style file; the files each step reads and writes.

## Method

1) Define steps and their file inputs and outputs. 2) Launch each worker fresh with explicit model and effort. 3) Run independent workers in parallel. 4) Record the model the host actually used. 5) Merge outputs through files.

## Expected artifact

Per-step outputs on disk and a cost record per worker.

## Check

Chapter cost and wall time fall versus a single agent while review results hold.

## Failure clue

Workers rereading everything; the host silently substituting another model.

## Provenance

DozenTwelve/Papermorph references/core/team.md

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:split-a-chapter-across-small-fresh-workers-on-the-cheapest-adequate-model provenance names 'dozentwelve papermorph'
