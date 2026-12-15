# Measure skill text against need and no-need scenarios

Method · `method:measure-skill-text-against-need-and-no-need-scenarios`

Tune a skill description by running it on staged scenarios where the action is needed and traps where it is not, with a saturation check, families of traps and sealed holdouts.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/cli/evals/dial-skill/README.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: offer trap, progress trap, skill description tuning, trigger eval
- 'skill description tuning' also names, in rank order: `verifier:headless-skill-trigger-eval-with-held-out-prompt-sets`
- 'trigger eval' also names, in rank order: `verifier:headless-skill-trigger-eval-with-held-out-prompt-sets`

## When to use

A skill fires too often or too rarely, or a new wording must be compared with the old one.

## Decide

Score need and no-need cases separately; when the first set saturates, archive it and add harder families; judge shipped text only on a holdout never read before.

## Inputs

Skill text versions, staged mini-repos with one-line tasks, a crowd of competing skills, the agent CLI.

## Method

Write scenarios in families (ask-first, late need, offer trap, progress trap, fyi trap); fix a train/val/test split; run reps per version with the crowd installed; record per-case rings and answer text; archive saturated baselines; write a fresh holdout with realistic hosts and no test words in any name; read it once per shipped text.

## Expected artifact

results.jsonl, summary.json and a table per skill version and split.

## Check

Spread between reps and splits is non-zero; holdout counts reported separately; a scan proves no file or folder name carries a test tell.

## Failure clue

Every split near ceiling (saturated), or the agent reacting to fake-looking hosts instead of to the need.

## Provenance

github.com/autonomous-ai/openharness cli/evals/dial-skill/README.md

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:measure-skill-text-against-need-and-no-need-scenarios provenance names 'autonomous ai openharness'

## Linked from

- [Skill-trigger eval with a distractor crowd and sealed holdouts](../verifier/skill-trigger-eval-with-distractor-crowd-and-sealed-holdouts.md) (`verifier:skill-trigger-eval-with-distractor-crowd-and-sealed-holdouts`) verifies this
