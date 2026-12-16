# Diagnose whether an agent can act as a dependency graph of probed vitals

Method · `method:diagnose-agent-readiness-as-a-vitals-dependency-graph`

Declare what an agent needs as probed vitals with dependency edges and capabilities as ANDs; attest to get can or cannot per capability plus root causes, treating failed reads as unknown.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/agent-vitals/plugins/agent-vitals/skills/agent-vitals/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: health check, readiness probe, root cause
- 'root cause' also names, in rank order: `method:expand-a-bug-into-its-violated-principle-and-every-violation`, `method:list-debug-hypotheses-with-evidence-before-changing-code`, `method:trace-a-defects-chain-of-cause-before-patching`, `method:debug-by-ranked-hypotheses-with-a-discriminating-check`, `method:fix-the-first-wrong-decision-not-the-symptom`

## When to use

An agent reports healthy but is not acting, or a can-it-act health check is needed.

## Decide

Dependents of a failed vital are blocked, not probed; unknown is distinct from down.

## Inputs

List of preconditions and their probes.

## Method

Declare vitals and capabilities; attest with a timeout; read root causes and remedies; serve the verdict JSON.

## Expected artifact

A verdict naming which capabilities work and the root blocker.

## Check

Root causes are the deepest failing vitals, not their symptoms.

## Failure clue

Many blocked vitals with one down ancestor point at that ancestor.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/agent-vitals/plugins/agent-vitals/skills/agent-vitals/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:diagnose-agent-readiness-as-a-vitals-dependency-graph provenance names 'nirholas three ws'
