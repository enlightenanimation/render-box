# Trace a defect's chain of cause before patching

Method · `method:trace-a-defects-chain-of-cause-before-patching`

Walk from the visible fault to the proximate cause, to the contract that was broken, then decide whether the fault is isolated or systemic before choosing between a local fix and a refactor.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/etiology/SKILL.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: bandaid fix, diagnostic ladder, etiology, root cause
- 'root cause' also names, in rank order: `method:expand-a-bug-into-its-violated-principle-and-every-violation`, `method:list-debug-hypotheses-with-evidence-before-changing-code`, `method:debug-by-ranked-hypotheses-with-a-discriminating-check`, `method:diagnose-agent-readiness-as-a-vitals-dependency-graph`, `method:fix-the-first-wrong-decision-not-the-symptom`

## When to use

Writing or reviewing any bug fix or quick-fix PR.

## Decide

A local patch only when the cause is genuinely local and leaks nowhere; otherwise fix at the broken contract.

## Inputs

The bug report, the code path.

## Method

Describe the presentation; find the proximate cause; name the contract it violates; check other callers for the same violation; choose fix scope and say which kind of fix it is.

## Expected artifact

A fix with its stated etiology.

## Check

Other sites violating the same contract are fixed or listed.

## Failure clue

The symptom is suppressed and reappears elsewhere.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/etiology/SKILL.md

## Links

- alternative to [Expand a bug into its violated principle and every violation](expand-a-bug-into-its-violated-principle-and-every-violation.md) (`method:expand-a-bug-into-its-violated-principle-and-every-violation`): same idea of fixing the broken rule, stated as a review ladder
- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:trace-a-defects-chain-of-cause-before-patching provenance names 'gridaco grida'
