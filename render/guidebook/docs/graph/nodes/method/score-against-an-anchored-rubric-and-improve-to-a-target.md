# Score against an anchored rubric and improve to a target

Method · `method:score-against-an-anchored-rubric-and-improve-to-a-target`

For a named score target, anchor a 1 to 10 scale with 3 to 5 two-point criteria per item, score each item from evidence, improve in rounds until all meet the bar, and report shortfalls plainly.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/workflow/workflow-score-to-target/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: get it to 8, quality bar, rubric loop, score out of 10
- 'score out of 10' also names, in rank order: `method:3d-wood-lighting-scorecard`, `method:game-dev-combat-skill-polish`

## When to use

A user asks to rate work out of 10 or to raise it to a named score.

## Decide

Apply the bar per item unless told average; record the bar as a standing rule.

## Inputs

Items, benchmark references, target score.

## Method

Restate target and scope. Write the anchored scale and per-item criteria. Score each item from screenshots or measurements, ideally by an independent judge. Fix the lowest items first, rescore, repeat. Keep before and after scorecards.

## Expected artifact

A before/after scorecard with every item at or above the target, or named gaps.

## Check

Independent rescoring agrees within a point.

## Failure clue

Scores inflate without new evidence, or items are scored as one blob.

## Provenance

mengto/skills agent-skills/workflow/workflow-score-to-target/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:score-against-an-anchored-rubric-and-improve-to-a-target provenance names 'mengto skills'
