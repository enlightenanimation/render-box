# Orchestrate a team with a task ledger and a per-round progress ledger

Method · `method:orchestrate-agents-with-a-task-ledger-and-progress-ledger`

A manager model writes a fact sheet and plan (task ledger), then each round asks a JSON-structured progress question (done? looping? who speaks next with what instruction?), replans by refreshing facts and plan when stalled, and writes the final answer.

- Source: https://github.com/microsoft/agent-framework/blob/f862651e605ec254eb2387b2ddfff46343235a29/python/samples/03-workflows/orchestrations/magentic_custom_prompts.py
- First published 2025-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/microsoft/agent-framework)
- Also called: magentic one, magentic orchestration, progress ledger, replanning manager, task ledger

## When to use

An open-ended task needs several specialist agents and the order of their turns cannot be fixed ahead.

## Decide

Keep the manager's progress step machine-parsed; customise only the wording of facts, plan and final report, and change the replan prompts together with the initial ones.

## Inputs

Task text, team roster with descriptions, the manager prompts.

## Method

1) Facts prompt: known, to look up, to derive, guesses. 2) Plan prompt over the team. 3) Each round, progress prompt returns JSON: request satisfied, in a loop, making progress, next speaker, instruction. 4) On stall count over a limit, refresh facts and plan with the update prompts and restart the round. 5) Final-answer prompt synthesises the result.

## Expected artifact

A transcript with ledger snapshots and a final answer.

## Check

Progress JSON parses every round; a forced stall triggers a replan that keeps the custom format.

## Failure clue

Custom report format vanishing mid-run because only the initial prompts were overridden; a changed progress schema that the parser rejects.

## Provenance

microsoft/agent-framework python/samples/03-workflows/orchestrations/magentic_custom_prompts.py

## Links

- part of [agent-framework](../repo/microsoft--agent-framework.md) (`repo:microsoft/agent-framework`): method:orchestrate-agents-with-a-task-ledger-and-progress-ledger provenance names 'microsoft agent framework'
