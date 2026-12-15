# Review a change against the mistake classes the repository already paid for

Method · `method:review-a-diff-against-the-repos-already-paid-for-mistake-classes`

A review skill holds checklists of bug classes this repository already shipped, each citing its PRs, resolves the review target first, and reports findings calibrated by real incidents.

- Source: https://github.com/xyz-tools/gcode-preview/blob/15239a1c525770bf7b8fa479d554e75db0a4952f/.agents/lessons-learned-review/SKILL.md
- First published 2017-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/xyz-tools/gcode-preview)
- Also called: code review, lessons learned, regression checklist

## When to use

Reviewing a branch, PR or working tree in a repository with a history of fixed bugs.

## Decide

Target resolution order: explicit target, current PR, local branch against base, uncommitted changes; severity follows real incidents.

## Inputs

The diff and the lesson checklists.

## Method

Resolve the target; read the diff shape; apply only relevant checklists; report each finding with the precedent PR.

## Expected artifact

One review report with findings tied to precedent incidents.

## Check

The regression eval of inverted historical fixes still catches each case and finds nothing in the clean case.

## Failure clue

Findings on a docs-only change mean the reviewer invents problems.

## Provenance

https://github.com/xyz-tools/gcode-preview/blob/15239a1c525770bf7b8fa479d554e75db0a4952f/.agents/lessons-learned-review/SKILL.md

## Links

- part of [gcode-preview](../repo/xyz-tools--gcode-preview.md) (`repo:xyz-tools/gcode-preview`): method:review-a-diff-against-the-repos-already-paid-for-mistake-classes provenance names 'xyz tools gcode preview'
- uses [Review-skill regression eval built from inverted historical fixes](../verifier/review-skill-regression-eval-from-inverted-historical-fixes.md) (`verifier:review-skill-regression-eval-from-inverted-historical-fixes`): read in xyz-tools/gcode-preview at 15239a1c5257: .agents/lessons-learned-review/SKILL.md

## Linked from

- [Review-skill regression eval built from inverted historical fixes](../verifier/review-skill-regression-eval-from-inverted-historical-fixes.md) (`verifier:review-skill-regression-eval-from-inverted-historical-fixes`) verifies this
