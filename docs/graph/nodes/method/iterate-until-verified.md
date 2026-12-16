# Iterate until verified: lock the task, turn ambition into gates, blind review

Method · `method:iterate-until-verified`

Preserve the original request as a contract, translate words like perfect or production-ready into observable gates, fan out work, have independent verifiers find failures first without the implementer's rationale, compare candidates blind and loop until gates pass.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/iterate-until-verified/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: blind review, harsh critic, quality gates, verification loop
- 'blind review' also names, in rank order: `method:review-a-pixel-sprite-as-a-flat-1x-silhouette-with-blind-dual-review`, `method:screen-records-with-two-blind-reviewers-and-a-mechanical-merge`, `verifier:blind-audiovisual-review-packet`
- 'verification loop' also names, in rank order: `method:build-the-screenshot-loop-first-then-gate-module-waves-with-critics`

## When to use

Substantial tasks asking for loops, subagents, critics, benchmarks or explicit quality gates.

## Decide

Prefer pass/fail gates over vague scores; never let the verification method replace the deliverable.

## Inputs

Original request, references, relevant quality dimensions.

## Method

Extract outcome, audience, inputs, constraints, permissions and definition of done; build a gate table (gate, method, pass condition, evidence); produce candidates; send to independent verifiers with rationale withheld; compare blind; fix failures; repeat until all gates pass; report evidence.

## Expected artifact

Delivered work plus a gate table with evidence.

## Check

Every gate has a recorded pass with evidence from an independent verifier.

## Failure clue

Requirements drifting from the original task, single wow-reaction gates, verifiers anchored by the implementer's self-assessment.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/iterate-until-verified/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:iterate-until-verified provenance names 'mengto skills'

## Linked from

- [Anchored 0-10 rubric scored by a fresh critic](../verifier/anchored-rubric-fresh-critic.md) (`verifier:anchored-rubric-fresh-critic`) verifies this
- [Gate table checked by independent blind verifiers](../verifier/gate-table-independent-verifier.md) (`verifier:gate-table-independent-verifier`) verifies this
