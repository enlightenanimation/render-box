# Select test reruns by input fingerprint

Method · `method:select-test-reruns-by-input-fingerprint`

Cache test results keyed by a hash of the lockfile, test config, test-support files and build defines, so a run repeats only tests whose inputs changed.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/src/test/cache/runner.test.ts
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: fingerprint selection, incremental tests, test cache

## When to use

A large suite is too slow to rerun on every agent change.

## Decide

Hash every input that can change a result (excluding per-commit defines like a version string); treat a missing input as part of the key.

## Inputs

Test files, support files, lockfile, config, defines, environment.

## Method

Compute a global key from shared inputs and a per-test key from its read files; reuse cached passes whose keys match; record failures and stalls separately.

## Expected artifact

A cache directory and a selected test list.

## Check

Changing one support file invalidates every test; changing only a version define invalidates none.

## Failure clue

Stale passes when an input the test reads is not in the key.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/src/test/cache/fingerprint.ts

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:select-test-reruns-by-input-fingerprint provenance names 'roam game org road machiners'
