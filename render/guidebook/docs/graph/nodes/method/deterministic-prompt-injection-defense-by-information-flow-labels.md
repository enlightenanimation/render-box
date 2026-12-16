# Defend agents against prompt injection with information-flow labels

Method · `method:deterministic-prompt-injection-defense-by-information-flow-labels`

Label content trusted or untrusted and by confidentiality, propagate labels most-restrictive-wins, check policy before each tool call, keep untrusted text behind variable references and read it only in a quarantined model call.

- Source: https://github.com/microsoft/agent-framework/blob/f862651e605ec254eb2387b2ddfff46343235a29/docs/decisions/0024-prompt-injection-defense.md
- First published 2025-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/microsoft/agent-framework)
- Also called: FIDES, information flow control, integrity labels, prompt injection defense, quarantined llm
- 'fides' also names, in rank order: `project:fides-information-flow-control`

## When to use

An agent reads external content (web, mail, MCP results) and can also take consequential tool actions.

## Decide

Use deterministic label enforcement in middleware rather than defensive prompt wording or sanitisation, which can be bypassed.

## Inputs

Tool list with properties (source integrity, accepts untrusted input, max confidentiality); MCP tool annotations; optional server-supplied result labels.

## Method

1) Tag inputs and tool results with integrity and confidentiality labels. 2) Combine labels most-restrictive-wins as content flows. 3) Before each tool call, block it if an untrusted-influenced context targets a tool not allowed to accept untrusted input, or data would leave above its confidentiality. 4) Store untrusted content in a variable store and pass only references to the planner model. 5) Let a quarantined model inspect the variable and return constrained results. 6) Log every label decision.

## Expected artifact

A label audit log and an agent whose privileged tools cannot fire on injected instructions.

## Check

Replay known injection cases: privileged tool calls are blocked deterministically and the audit log shows the label path.

## Failure clue

Overly broad allowlists of tools that accept untrusted input; labels dropped by a tool that does not propagate them.

## Provenance

microsoft/agent-framework docs/decisions/0024-prompt-injection-defense.md; docs/features/FIDES_IMPLEMENTATION_SUMMARY.md (after Costa et al., 2025)

## Links

- part of [agent-framework](../repo/microsoft--agent-framework.md) (`repo:microsoft/agent-framework`): method:deterministic-prompt-injection-defense-by-information-flow-labels provenance names 'microsoft agent framework'

## Linked from

- [FIDES information-flow control for agents](../project/fides-information-flow-control.md) (`project:fides-information-flow-control`) implements this
