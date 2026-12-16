# Compare generation models on one brief with normalized inputs

Method · `method:normalized-model-bake-off-on-one-brief`

Run one unchanged brief across three to five shortlisted models, normalize the parameters each schema forces to differ, price each with a dry run, launch together, then report cost, seconds and pass/fail criteria written before the first paid call.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-model-comparison/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: choose default model, compare image models, model bake-off
- 'model bake off' also names, in rank order: `method:compare-agent-harnesses-in-clean-room-workspaces`

## When to use

Choosing a default model, or a user asks which model is best for a brief.

## Decide

Hold the brief and inputs fixed; record every field a schema forced to differ; judge only on criteria fixed in advance.

## Inputs

Brief text, reference assets, 3-5 pass/fail criteria, candidate shortlist.

## Method

Frame the brief and criteria; shortlist candidates; read each schema for shared fields, caps and prompt-rewriting flags; dry-run price every candidate; start all jobs without waiting and wait on them together; take cost from the quote and seconds from job timestamps; lay results in one grid and score each criterion; deliver a table with provenance per number.

## Expected artifact

A comparison grid image and a table of cost, latency and criterion verdicts per model.

## Check

Each number cites its source (quote, job timestamps); criteria file predates the runs.

## Failure clue

A model silently rewrote the prompt or capped resolution, so it lost on an input difference, not quality.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-model-comparison/SKILL.md

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:normalized-model-bake-off-on-one-brief provenance names 'scenario labs skills'
- uses [Refine generations against a written rubric with targeted fixes and a round cap](rubric-first-refine-loop-with-cheapest-fix-and-round-cap.md) (`method:rubric-first-refine-loop-with-cheapest-fix-and-round-cap`): read in scenario-labs/skills at 65cdc363ac00: skills/scenario-model-comparison/SKILL.md names 'refine loop'
