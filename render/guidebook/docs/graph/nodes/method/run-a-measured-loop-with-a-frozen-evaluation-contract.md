# Run a measured loop with a frozen evaluation contract

Method · `method:run-a-measured-loop-with-a-frozen-evaluation-contract`

Before an improve-and-measure loop, fix one unattended command that prints one number with a declared direction and a baseline; the loop may not edit the harness, and keeps only attempts that move the number.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/ulw-loop/references/measured-loop-discipline.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: autoresearch loop, eval contract, measured loop, non-gameable metric

## When to use

A long-horizon loop whose goal has a score (benchmark, eval, render metric).

## Decide

If the command needs prompts or a human reading, or yields several numbers without one compared value, the loop is unmeasured and decides on gates instead of inventing a score.

## Inputs

Score command, metric meaning, direction, baseline.

## Method

Record command, metric, direction, harness_mutable=false and baseline; run each attempt; keep or discard by the number; changing the contract starts a new baseline, never compared with the old.

## Expected artifact

Loop ledger with the contract and per-attempt scores.

## Check

Fixtures and scorer unchanged across the run; every kept attempt beats the incumbent.

## Failure clue

Editing the scorer mid-run; a fabricated metric making arbitrary discards look principled.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/ulw-loop/references/measured-loop-discipline.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:run-a-measured-loop-with-a-frozen-evaluation-contract provenance names 'rlaope oh my hermes'
