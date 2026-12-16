# Shadow a working agent with a read-only advisor

Method · `method:shadow-a-working-agent-with-a-read-only-advisor`

Run a second model that reads the main agent's transcript incrementally, verifies suspicions with read-only tools and sends few, non-repeating notes or rare blockers, staying silent when the agent is on track.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/advisor/system.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: advisor model, peer reviewer, watchdog agent

## When to use

Long agent runs drift from the user's ask, declare done on thin verification, or chase rabbit holes.

## Decide

Add a peer advisor with read-only tools and a strict note budget rather than a reviewer at the end.

## Inputs

Incremental transcript including reasoning; read/grep/glob tools; a per-update note cap.

## Method

Feed the advisor each new transcript slice. It may make 2-3 tool calls per update to check a suspicion, then emits at most a few notes; it never restates errors the agent already saw, never repeats advice, and escalates an earlier note to a blocker only when new evidence makes it critical. Silence is the default.

## Expected artifact

Short advice notes injected into the main agent's context at update boundaries.

## Check

Measure how often notes change the agent's next action and how often they repeat known facts.

## Failure clue

Advisor floods the context with restated diagnostics, or edits files itself.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/advisor/system.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:shadow-a-working-agent-with-a-read-only-advisor provenance names 'can1357 oh my pi'
