# Critique a UI with isolated design review and detector passes

Method · `method:critique-a-ui-with-isolated-design-review-and-detector-passes`

Run a design assessment (heuristics, cognitive load, personas) and a deterministic detector/browser assessment as two isolated sub-agents, keep detector output away until the design review finishes, then synthesize prioritized P0-P3 findings.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/.claude/skills/impeccable/reference/critique.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: design critique, heuristic review, ui review
- 'design critique' also names, in rank order: `method:score-a-design-on-five-dimensions-with-evidence-bands`
- 'ui review' also names, in rank order: `method:review-ui-code-against-fetched-interface-guidelines`

## When to use

Someone asks what is wrong with a page or component design.

## Decide

Isolate the two assessments when a sub-agent tool exists; otherwise run inline and put a degraded banner on the first line; a skipped detector fails the critique.

## Inputs

One resolved target (route or file), a browser if viewable, the detector.

## Method

Resolve the target; spawn assessment A with the rubric path (scores, cognitive load, personas) and assessment B (detector plus browser evidence); synthesize with severities; persist a snapshot; ask the user what to improve next; stop any server you started.

## Expected artifact

A critique report with scored heuristics and P0-P3 findings, plus an archived snapshot.

## Check

Both assessments present or a degraded banner; detector actually ran; findings cite rendered evidence.

## Failure clue

Detector findings anchoring the design judgement; silent single-context critique.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/critique.md, critique-rubric.md; .claude/agents/impeccable-finish-reviewer.md

## Links

- alternative to [Weighted design jury panel with adapter conformance](../verifier/weighted-design-jury-panel.md) (`verifier:weighted-design-jury-panel`): two isolated assessments, one deterministic, instead of a weighted jury
- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:critique-a-ui-with-isolated-design-review-and-detector-passes provenance names 'pbakaus impeccable'
