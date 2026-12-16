# In-game changelog as a release ledger tied to production history

Method · `method:build-game-changelog`

Keep one authoritative ledger of player-received releases with contiguous versions reconstructed from deployments and Git, display the newest version everywhere, and verify count, order, continuity and the live build.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-changelog/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: changelog, release ledger, versioning
- 'changelog' also names, in rank order: `method:summarise-commits-by-mapping-file-diffs-then-reducing`
- 'versioning' also names, in rank order: `skill:render-box-templated-batch-video`

## When to use

Adding or reconstructing a game's version screen and release history.

## Decide

A version identifies a successful production release, not a commit.

## Inputs

Deployment history, Git log, game menu system.

## Method

Backfill entries from deployments; define bump rules; render ledger UI with accessible toggle, close and Escape; verify ordering and continuity; check the live game shows the expected version.

## Expected artifact

A changelog ledger and screen.

## Check

Ledger count, ordering, uniqueness, continuity; live version matches newest entry.

## Failure clue

Displayed version out of sync with live build, gaps in numbering.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-changelog/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-changelog provenance names 'mengto skills'
