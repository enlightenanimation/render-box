# List debug hypotheses with evidence before changing code

Method · `method:list-debug-hypotheses-with-evidence-before-changing-code`

Make the agent write every hypothesis and the evidence for and against it into a debug file before editing code, then test the hypothesis with no contrary evidence first.

- Source: https://github.com/forget-c/jellyfish/blob/f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff/.agents/skills/diagnosing-bugs/SKILL.md
- Status: proposed
- First published 2026-03-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Forget-C/Jellyfish)
- Also called: DEBUG.md, debug hypothesis, root cause
- 'root cause' also names, in rank order: `method:expand-a-bug-into-its-violated-principle-and-every-violation`, `method:trace-a-defects-chain-of-cause-before-patching`, `method:debug-by-ranked-hypotheses-with-a-discriminating-check`, `method:diagnose-agent-readiness-as-a-vitals-dependency-graph`, `method:fix-the-first-wrong-decision-not-the-symptom`

## When to use

An agent has spent many attempts fixing a bug by editing code without converging.

## Decide

Stop editing; rank hypotheses by evidence and run the smallest experiment on the strongest.

## Inputs

Failing behaviour, logs, code access.

## Method

Create DEBUG.md; list each hypothesis with supporting and refuting evidence; design a minimal experiment for the one without refuting evidence; record the result; only then change code.

## Expected artifact

DEBUG.md with hypotheses, evidence and experiment results; one targeted fix.

## Check

Fix lands after a recorded experiment; token spend drops versus blind retries.

## Failure clue

All hypotheses have contrary evidence: the list is incomplete, collect more observations first.

## Provenance

saved reference; repo:lichamnesia/lich-skills skills/debug-hypothesis

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`): graph-locators.json: definition read in forget-c/jellyfish at f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff, .agents/skills/diagnosing-bugs/SKILL.md
- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`): method:list-debug-hypotheses-with-evidence-before-changing-code provenance names 'lichamnesia lich skills'
