# Fix the first wrong decision, not the symptom

Method · `method:fix-the-first-wrong-decision-not-the-symptom`

Debugging rule for agents: reproduce, ask why until reaching a wrong decision in code, and add a guard only when the state it handles is legitimate.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/.agents/skills/fix-root-cause/SKILL.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: debugging, no workaround, root cause
- 'root cause' also names, in rank order: `method:expand-a-bug-into-its-violated-principle-and-every-violation`, `method:list-debug-hypotheses-with-evidence-before-changing-code`, `method:trace-a-defects-chain-of-cause-before-patching`, `method:debug-by-ranked-hypotheses-with-a-discriminating-check`, `method:diagnose-agent-readiness-as-a-vitals-dependency-graph`

## When to use

An agent is debugging any failure, including a render or pipeline error.

## Decide

If the triggering state is legitimate, fix the code that broke on it; if the state should never exist, find what produced it instead of guarding.

## Inputs

A reproducible failure and access to actual state and errors.

## Method

Reproduce; instrument rather than guess; walk back each consequence to its cause; suspect persisted state (caches, config, locks) for failures after restart; search for every instance of the same fault; propose a cheap always-on signal that would have shown the deciding fact.

## Expected artifact

A fix at the origin plus, when the dig was deep, a new diagnostic signal.

## Check

The original reproduction passes and the same pattern elsewhere is fixed; no new retries, clamps or swallowed errors were added.

## Failure clue

A workaround that needs a long comment to justify it; clamped values or retries that make the symptom vanish.

## Provenance

remotion-dev/remotion .agents/skills/fix-root-cause/SKILL.md

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:fix-the-first-wrong-decision-not-the-symptom provenance names 'remotion dev remotion'
