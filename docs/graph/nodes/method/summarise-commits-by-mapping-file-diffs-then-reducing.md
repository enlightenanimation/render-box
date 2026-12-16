# Summarise commits by mapping file diffs, then reducing

Method · `method:summarise-commits-by-mapping-file-diffs-then-reducing`

Write commit messages and changelogs by first extracting 0-5 grounded past-tense observations per changed file in batches, then reducing them into a conventional type, scope and summary.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/commit/conventional/prompts/map.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: changelog, commit message generation
- 'changelog' also names, in rank order: `method:build-game-changelog`

## When to use

A large diff needs an accurate commit message or changelog without exceeding context.

## Decide

Map per file with factual observations only; classify only in the reduce step.

## Inputs

Per-file diffs in batches, related files for name resolution.

## Method

Map: per file, short observations, omit formatting and import order, note user-visible changes. Reduce: choose type and scope, write summary and body, optionally split into several commits after confirmation.

## Expected artifact

A conventional commit message or changelog entry.

## Check

Check every observation traces to a diff hunk.

## Failure clue

Observations about files that were only context, or guessed intent.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/commit/conventional/prompts/map.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:summarise-commits-by-mapping-file-diffs-then-reducing provenance names 'can1357 oh my pi'
