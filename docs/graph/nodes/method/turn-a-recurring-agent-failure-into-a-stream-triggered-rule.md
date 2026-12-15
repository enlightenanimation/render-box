# Turn a recurring agent failure into a stream-triggered rule

Method · `method:turn-a-recurring-agent-failure-into-a-stream-triggered-rule`

When a person is frustrated by a repeated agent behaviour, have the model write a rule file with a trigger pattern over its streamed text, thinking or tool calls; when the pattern fires mid-stream, the rule's guidance interrupts and corrects.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/omfg-user.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: TTSR, behaviour rules, stream rules

## When to use

The same agent mistake recurs across sessions.

## Decide

Encode the correction as a scoped trigger rule checked during streaming, not as more system prompt text.

## Inputs

The conversation showing the failure; rule format with scope and pattern.

## Method

Identify the earliest observable sign of the behaviour; write a markdown rule with frontmatter scope (prose, thinking, tool) and pattern; body states the correction; the harness checks streams and injects the body on a match.

## Expected artifact

A rule file that would have caught the failure earlier.

## Check

Replay the original conversation and confirm the rule fires before the bad action.

## Failure clue

Patterns too broad fire on normal text.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/omfg-user.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:turn-a-recurring-agent-failure-into-a-stream-triggered-rule provenance names 'can1357 oh my pi'
