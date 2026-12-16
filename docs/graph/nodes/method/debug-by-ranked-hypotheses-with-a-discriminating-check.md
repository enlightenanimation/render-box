# Debug by ranked hypotheses, each with a discriminating check

Method · `method:debug-by-ranked-hypotheses-with-a-discriminating-check`

For a hard bug, write down the symptom, list candidate causes ranked by likelihood, and for each name one cheap observation that would confirm or rule it out; run them in order and log results before fixing.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/structured-debugging/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: heap snapshot leak, hypothesis driven debugging, reproduce first, root cause
- 'root cause' also names, in rank order: `method:expand-a-bug-into-its-violated-principle-and-every-violation`, `method:list-debug-hypotheses-with-evidence-before-changing-code`, `method:trace-a-defects-chain-of-cause-before-patching`, `method:diagnose-agent-readiness-as-a-vitals-dependency-graph`, `method:fix-the-first-wrong-decision-not-the-symptom`

## When to use

A bug resists a first guess, or a leak, hang or empty output has no obvious cause.

## Decide

Reproduce first; pick the check that splits the most hypotheses; fix only the confirmed cause.

## Inputs

A reproduction, logs, profiler or heap snapshots.

## Method

Reproduce; record the symptom; rank hypotheses; for each define a discriminating check; run checks, recording evidence; when one is confirmed, write a failing test, fix, and show the test passes; for leaks, compare heap snapshots across repeated actions and follow retainers.

## Expected artifact

A debugging log with evidence per hypothesis, a regression test and the fix.

## Check

The regression test fails before and passes after the fix.

## Failure clue

A fix lands without a hypothesis being confirmed.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/structured-debugging/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/memory-leak-debug/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/.qwen/skills/bugfix/SKILL.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:debug-by-ranked-hypotheses-with-a-discriminating-check provenance names 'qwenlm qwen code'
