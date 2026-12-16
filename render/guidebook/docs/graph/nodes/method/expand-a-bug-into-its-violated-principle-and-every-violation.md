# Expand a bug into its violated principle and every violation

Method · `method:expand-a-bug-into-its-violated-principle-and-every-violation`

Before designing a fix, restate the bug, name the principle it breaks, describe correct behaviour, list every violation as file:line, and plan one fix of the shared cause with verification hypotheses.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/design-bug.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: bug expansion, find every violation, root cause
- 'root cause' also names, in rank order: `method:list-debug-hypotheses-with-evidence-before-changing-code`, `method:trace-a-defects-chain-of-cause-before-patching`, `method:debug-by-ranked-hypotheses-with-a-discriminating-check`, `method:diagnose-agent-readiness-as-a-vitals-dependency-graph`, `method:fix-the-first-wrong-decision-not-the-symptom`

## When to use

A bug report arrives and a quick patch would fix only the reported symptom.

## Decide

Fix the shared cause, not the instance; the plan must close every listed violation or say why one stays open.

## Inputs

The bug report (untrusted), game docs, code search.

## Method

Restate; name the violated principle; describe correct behaviour with the doc that says so; search for every violation; plan the shared fix; add reproduction steps, constraints to keep, and the checks plus searches that must find nothing after the fix. Skip the expansion on revisions.

## Expected artifact

A 'Bug expansion' section in the task file.

## Check

After the fix, the recorded searches return no violation and the reproduction passes.

## Failure clue

Claiming a skill ran when it was not installed; a plan that fixes one call site of a repeated fault.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/prompts/design-bug.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:expand-a-bug-into-its-violated-principle-and-every-violation provenance names 'roam game org road machiners'

## Linked from

- [Trace a defect's chain of cause before patching](trace-a-defects-chain-of-cause-before-patching.md) (`method:trace-a-defects-chain-of-cause-before-patching`) alternative to this
