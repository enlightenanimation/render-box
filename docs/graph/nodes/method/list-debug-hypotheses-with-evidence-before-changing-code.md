# List debug hypotheses with evidence before changing code

Method · `method:list-debug-hypotheses-with-evidence-before-changing-code`

Make the agent write every hypothesis and the evidence for and against it into a debug file before editing code, then test the hypothesis with no contrary evidence first.

- Status: proposed
- Also called: DEBUG.md, debug hypothesis, root cause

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

post:2043469166418735204; repo:lichamnesia/lich-skills skills/debug-hypothesis

## Links

- part of [lich-skills](../repo/lichamnesia--lich-skills.md) (`repo:lichamnesia/lich-skills`)
