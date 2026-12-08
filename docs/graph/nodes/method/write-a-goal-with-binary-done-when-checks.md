# Write an agent goal with binary done-when checks

Method · `method:write-a-goal-with-binary-done-when-checks`

Turn a fuzzy intention into one outcome with numbered yes/no checks that leave evidence in the transcript, guardrails, a budget and a stop condition, so an automatic verifier can judge completion.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/goal-draft/SKILL.md
- Also called: done when checks, goal draft, verifiable objective

## When to use

Before starting a long autonomous agent run judged by a goal verifier.

## Decide

One outcome per goal; each check binary and observable in the transcript; name what blocks rather than guessing.

## Inputs

The user's intention, repository context.

## Method

State the outcome; list numbered done-when checks each producing visible evidence; add guardrails and a budget; add a blocked condition; review that no check needs human taste.

## Expected artifact

A goal text ready for the verifier.

## Check

A reviewer can mark each check from the transcript alone.

## Failure clue

Checks like 'code is clean' that no verifier can decide.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/goal-draft/SKILL.md

## Links

- alternative to [Audit deliverables against evidence before declaring a goal done](audit-deliverables-against-evidence-before-declaring-a-goal-done.md) (`method:audit-deliverables-against-evidence-before-declaring-a-goal-done`): that one audits at the end; this one writes the checks up front
- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`)
