# Resolve agent merge conflicts keeping both intents

Method · `method:resolve-agent-merge-conflicts-keeping-both-intents`

A merge-round agent reads both sides' commits, keeps what each meant, carries changes across moves and deletions, runs focused checks, and stops to report when keeping both needs a product choice.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/integrate.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: hotfix integration, keep both sides, merge conflict agent

## When to use

An approved branch or hotfix must merge onto a base that moved.

## Decide

Never take one side to finish; rewrite the approved change onto moved code; when main changed the same rule another way or removed what the fix touches, drop the approval and explain instead of choosing.

## Inputs

The conflicted file list, git log --merge, both diffs, the approved build id, focused tests.

## Method

Read both sides; for a delete-versus-change conflict carry the change to where the deleting side moved the code or drop it if the feature was removed; run typecheck and nearby tests; check the approved behaviour still holds by comparing against the approved build; commit with --no-edit; write a short intent-changed note when a product choice is needed.

## Expected artifact

A merge commit, or an intent-changed note that sends the merged build back to the human.

## Check

Focused tests and typecheck pass; diff from the approved build shows only main's gains plus mechanical fixes.

## Failure clue

Incoming fixes from a member silently dropped; a hotfix that no longer plays the way it was approved.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/branch-merge.md ; factory/prompts/card-merge.md ; factory/prompts/integrate.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:resolve-agent-merge-conflicts-keeping-both-intents provenance names 'roam game org road machiners'
