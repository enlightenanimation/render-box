# Groom a public request into its underlying need

Method · `method:groom-a-public-request-into-its-underlying-need`

Triage step that lists every point of a player request, names the real need, checks what the game already has, drafts two to four versions and picks one that passes fixed tests.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/groom.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: feature request refinement, find the real need, request grooming, triage
- 'triage' also names, in rank order: `method:write-a-verified-file-and-line-fix-brief`

## When to use

A public feature request arrives worded as one player's solution rather than the need behind it.

## Decide

Keep every point that passes the tests; drop or change a point only when it fails one; prefer a version that makes one shared rule from existing pieces.

## Inputs

The issue text and comments (untrusted), the game docs and code, the list of other issues with states and labels, attached images.

## Method

List each distinct point in the player's words; read each as an informed player; state the need in one sentence; search docs, code and existing issues for what already serves it; draft two to four versions; pick the best; choose verdict, bundle and complexity.

## Expected artifact

A groomed request file the design stage treats as trusted, with verdict and bundle.

## Check

Each kept point maps to the chosen version; rejected points name the failed test.

## Failure clue

A groomed version that silently drops a player point, or one that copies the player's wording as the spec.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/groom.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:groom-a-public-request-into-its-underlying-need provenance names 'roam game org road machiners'
