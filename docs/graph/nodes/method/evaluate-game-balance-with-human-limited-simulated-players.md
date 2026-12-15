# Evaluate game balance with human-limited simulated players

Method · `method:evaluate-game-balance-with-human-limited-simulated-players`

Measure balance from telemetry of simulated players whose reaction time and input rate are capped to human limits, comparing monotonous and exploratory policies to see whether skill is rewarded, then set difficulty and pacing targets.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/evaluating-gameplay-balance/SKILL.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: difficulty tuning, gameplay balance, simulated players, telemetry

## When to use

Tuning difficulty, timers, spawns or scoring of any game.

## Decide

Skilled exploratory play must beat monotonous play by a clear margin; change one parameter at a time.

## Inputs

Game build with telemetry, bot policies.

## Method

Write bots with human limits; run many seeds per policy; record deaths, scores, spawns; compare distributions; adjust one parameter; rerun.

## Expected artifact

Balance report with distributions per policy and proposed targets.

## Check

After the change the skilled policy wins by the target margin.

## Failure clue

Superhuman bots make any difficulty look fine.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/evaluating-gameplay-balance/SKILL.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:evaluate-game-balance-with-human-limited-simulated-players provenance names 'roam game org road machiners'
