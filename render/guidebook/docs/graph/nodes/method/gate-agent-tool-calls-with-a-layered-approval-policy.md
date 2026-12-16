# Gate agent tool calls with a layered approval policy

Method · `method:gate-agent-tool-calls-with-a-layered-approval-policy`

Route each tool call through an ordered list of approvers matched by tool name and arguments; each can approve, modify, reject, escalate or terminate, ending at a human when needed.

- Source: https://github.com/ukgovernmentbeis/inspect_ai/blob/e7427351624c8cbdb093c01301649e9919a17323/CHANGELOG.md
- First published 2023-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/UKGovernmentBEIS/inspect_ai)
- Also called: approval policy, human in the loop, tool approval

## When to use

An agent can run commands or change files and some calls need review.

## Decide

Auto-approve safe patterns, escalate the rest, keep human approval last.

## Inputs

Policy file mapping tool patterns to approvers.

## Method

Write the policy; attach it to the run; log every decision; allow a human to intervene mid-sample.

## Expected artifact

A run whose log records each approval decision.

## Check

Policy test cases (approve, modify, reject, escalate) pass.

## Failure clue

Broad patterns auto-approving destructive calls.

## Provenance

ukgovernmentbeis/inspect_ai examples/approval, examples/intervention, tests/approval

## Links

- part of [Inspect](../repo/ukgovernmentbeis--inspect_ai.md) (`repo:ukgovernmentbeis/inspect_ai`): method:gate-agent-tool-calls-with-a-layered-approval-policy provenance names 'ukgovernmentbeis inspect ai'
