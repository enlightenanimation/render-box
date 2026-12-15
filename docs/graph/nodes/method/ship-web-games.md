# Ship a verified web game commit and prove the deployment

Method · `method:ship-web-games`

Release only an exact validated commit, run tests, checks and build, deploy that commit, then prove the live game (load, first input, core interaction, assets, saves, console, performance) and keep rollback ready.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/ship-web-games/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: production smoke test, release checklist, ship game

## When to use

Deploying a playable web game.

## Decide

A local green build is not proof; verify the deployed game.

## Inputs

Integration commit, deploy target.

## Method

Confirm commit; run checks and build; deploy exact commit; poll status; open production; run smoke checks; write notes; clean QA resources.

## Expected artifact

A deployed verified release.

## Check

Production smoke: load, first input, one core interaction, assets, saves, console clean.

## Failure clue

Deploying unvalidated commits, declaring success from a build log.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/ship-web-games/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:ship-web-games provenance names 'mengto skills'
