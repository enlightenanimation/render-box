# Keep each game test guarding one rule

Method · `method:keep-each-game-test-guarding-one-rule`

Test rules for an agent-maintained game: each test guards one named rule, fixers keep every case, seed and roll, never add time limits and never re-pin a golden to what new code produced.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/testing.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: flaky tests agents, golden repinning, test hygiene

## When to use

Agents fix failing or slow tests and the cheapest path to green erodes what the suite guards.

## Decide

Find the rule the test guards before touching it; build small worlds instead of whole start worlds; measure cost locally; treat a re-pinned random stream as a deleted test.

## Inputs

The failing test, docs/testing.md, the incident log.

## Method

Identify the guarded rule; keep all cases and seeds; fix the code or the setup, not the expectation; update the game doc a behaviour change makes stale in the same commit; select reruns by an input fingerprint cache.

## Expected artifact

Passing tests whose assertions still name their rule.

## Check

A diff of a test fix shows no removed cases, loosened tolerances or new time limits.

## Failure clue

Goldens that move with every new prop; tests reaching rules through the whole map; limits raised test by test.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/testing.md ; factory/prompts/fix-docs.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:keep-each-game-test-guarding-one-rule provenance names 'roam game org road machiners'

## Linked from

- [Fixed-scene frame-time bench](../verifier/fixed-scene-frame-time-bench.md) (`verifier:fixed-scene-frame-time-bench`) verifies this
