# Decide whether work goes to a subagent by context need

Method · `method:decide-whether-work-goes-to-a-subagent-by-context-need`

Default to one main loop; split only for measured context degradation, parallel disposable work, or tool and instruction conflict, and only for steps whose raw intermediate output will not be needed again.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/ronny/skills/subagent-split-check/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: multi-agent architecture, subagent split, when to use subagents

## When to use

Before spawning subagents or designing a multi-agent layout.

## Decide

Ask: will we need the raw intermediate output later, or only a conclusion? Split only for conclusion-only work; never split by team or topic.

## Inputs

The task's steps, eval evidence of degradation, tool list.

## Method

Check the three split conditions; try cheaper fixes first (merge and defer tools, move procedures into skills, write state to files); if splitting, cut where the subtask barely depends on the rest and returns a compact result; expose the subagent as a tool so the main agent keeps the user conversation; audit existing subagents for merging back.

## Expected artifact

A split decision with its reason, or a cheaper fix.

## Check

Eval shows the split helps; handoffs carry conclusions, not lossy summaries of needed detail.

## Failure clue

Subagents per team causing lossy handoffs, raw outputs needed later lost in a summary.

## Provenance

MiniMax-AI/mcode-stack stacks/ronny/skills/subagent-split-check/SKILL.md

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:decide-whether-work-goes-to-a-subagent-by-context-need provenance names 'minimax ai mcode stack'
