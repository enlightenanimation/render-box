# Release playtest with seeded replay and bounded fix plays

Method · `method:release-playtest-with-seeded-replay-and-bounded-fix-plays`

An agent plays the release candidate on a fixed seed, classifies each finding (important, balance, old), fixes only what this release broke, then the factory replays the same seed on the fixes for a bounded number of plays; the last play can only pass or block.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/release-playtest.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: playtest triage, release playtest, seed replay

## When to use

Before shipping a release of an agent-maintained game.

## Decide

Crashes, stalls and broken rules block; balance shifts never block and become issues; fixes stay within this release's findings.

## Inputs

Release commit, baseline log, seed, play budget.

## Method

Play on the seed and log; compare with the baseline; classify findings into a structured file; fix release-caused breaks; replay the same seed; check each fix holds and nothing new broke; resume a dead job from the same clone; final play passes or blocks.

## Expected artifact

A playtest JSON and summary plus fix commits.

## Check

Replay shows each fixed failure gone and no new important finding.

## Failure clue

Balance findings are 'fixed' to make the release pass.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/release-playtest.md; https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/release-playtest-replay.md; https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/release-playtest-review.md

## Links

- part of [Run an issue-to-release agent factory with one human approver](run-an-issue-to-release-agent-factory-with-one-human-approver.md) (`method:run-an-issue-to-release-agent-factory-with-one-human-approver`): read in roam-game-org/road-machiners at 29f6415f67c2: factory/prompts/release-playtest-checks.md
- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:release-playtest-with-seeded-replay-and-bounded-fix-plays provenance names 'roam game org road machiners'
