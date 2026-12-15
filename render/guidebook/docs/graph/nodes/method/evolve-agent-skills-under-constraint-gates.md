# Evolve agent skills under constraint gates

Method · `method:evolve-agent-skills-under-constraint-gates`

Improve a skill, tool description or prompt by reflective evolutionary search: build an eval set, let an optimiser read execution traces to propose variants, keep only variants that pass tests, size limits and benchmarks, and open a reviewed change.

- Source: https://github.com/nousresearch/hermes-agent-self-evolution/blob/0a929e3aa20e15cf04dc7c28492a7d41a5139125/README.md
- First published 2026-03-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/NousResearch/hermes-agent-self-evolution)
- Also called: dspy, gepa, prompt evolution, self evolution, skill optimisation
- 'gepa' also names, in rank order: `paper:arxiv:2507.19457`
- 'prompt evolution' also names, in rank order: `paper:arxiv:2507.19457`
- 'skill optimisation' also names, in rank order: `method:tune-a-skill-document-from-scored-agent-rollouts`

## When to use

A skill or prompt underperforms and you have a way to score runs.

## Decide

Mutate text only; gate every candidate on hard constraints before comparing scores.

## Inputs

Current skill text, eval dataset (synthetic or real), scorer, constraint list.

## Method

Generate or load the eval set; run the optimiser over traces; evaluate candidates; drop any failing tests, size caps or benchmarks; pick the best; submit as a pull request for human review.

## Expected artifact

An improved skill variant with its scores.

## Check

Held-out eval score beats the original and every constraint gate passes.

## Failure clue

Overfitting to a synthetic eval set; skills growing past size limits.

## Provenance

nousresearch/hermes-agent-self-evolution README.md, PLAN.md

## Links

- part of [hermes-agent-self-evolution](../repo/nousresearch--hermes-agent-self-evolution.md) (`repo:nousresearch/hermes-agent-self-evolution`): method:evolve-agent-skills-under-constraint-gates provenance names 'nousresearch hermes agent self evolution'

## Linked from

- [Refine an agent harness by propose, probe, compose](refine-an-agent-harness-by-propose-probe-compose.md) (`method:refine-an-agent-harness-by-propose-probe-compose`) alternative to this
