# Audit a game concept for dominant policies and unreachable goals

Method · `method:audit-a-game-concept-for-dominant-policies-and-unreachable-goals`

Attack a rule spec or prototype adversarially: look for goals no one can reach, one simple policy that beats everything, choices that stop mattering, irrelevant mechanics and reward exploits, separating shown defects from suspicions.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/stress-testing-game-concepts/SKILL.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: design audit, dominant strategy, game concept stress test
- 'design audit' also names, in rank order: `method:score-a-design-on-five-dimensions-with-evidence-bands`, `method:audit-ai-design-slop`
- 'dominant strategy' also names, in rank order: `method:balance-a-game-economy-with-resource-ledgers-and-paired-replays`

## When to use

Before building or after prototyping a game mechanic.

## Decide

Report demonstrated defects separately from untested claims; prefer a simulated or worked counterexample.

## Inputs

Concept or rule spec, prototype if any.

## Method

List goals and check reachability; try naive policies against the rules; look for mechanics no good policy uses; probe rewards for exploits; write each finding with evidence or mark it unproven.

## Expected artifact

An audit list of defects with evidence.

## Check

Each demonstrated defect has a counterexample.

## Failure clue

Claims of depth with no policy tested.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/stress-testing-game-concepts/SKILL.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:audit-a-game-concept-for-dominant-policies-and-unreachable-goals provenance names 'roam game org road machiners'
