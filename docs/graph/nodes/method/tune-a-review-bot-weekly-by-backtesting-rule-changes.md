# Tune a review bot weekly by backtesting rule changes

Method · `method:tune-a-review-bot-weekly-by-backtesting-rule-changes`

Measure the bot on last week's PRs (threads per PR, answered versus dismissed kinds, misses fixed by later PRs, cost, time to merge), propose at most three rule changes, backtest them on past PRs with known outcomes, have an independent check recompute the numbers, and change rules only after a person approves.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/jiachen/skills/pr-review-tuning/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: backtest rules, noise and misses, review bot tuning, self-tuning loop

## When to use

A review bot has run long enough to have outcomes to learn from.

## Decide

A change that helps one goal may not clearly hurt another; first run only measures; humans approve.

## Inputs

Recent PRs with threads and replies, decisions in force.

## Method

Collect PR data; compute metrics; judge which threads were noise and which later fixes were misses; write up to three proposals with candidate rule files; backtest each on past PRs; recompute independently; report trade-offs; apply only approved proposals and log the decision.

## Expected artifact

Weekly metrics, proposals with backtests, a decisions log.

## Check

Backtested threads per PR fall without more post-merge fixes.

## Failure clue

Rules changed from anecdotes, a tuned bot that silences real misses.

## Provenance

MiniMax-AI/mcode-stack stacks/jiachen/skills/pr-review-tuning/SKILL.md, scripts/test

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:tune-a-review-bot-weekly-by-backtesting-rule-changes provenance names 'minimax ai mcode stack'
- uses [Review a PR by lenses, then refute each finding with a verifier model](review-a-pr-by-lenses-then-refute-each-finding-with-a-verifier-model.md) (`method:review-a-pr-by-lenses-then-refute-each-finding-with-a-verifier-model`): read in minimax-ai/mcode-stack at 0db1b4fb3b62: stacks/jiachen/skills/pr-review-tuning/scripts/test/backtest.test.mjs names 'mcode review'
