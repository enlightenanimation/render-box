# Review an agent trajectory into harness fixes

Method · `method:review-an-agent-trajectory-into-harness-fixes`

After a task passes or fails, read how the agent got there (tools called, detours, unverified assumptions, wasted round trips) and turn each finding into a concrete prompt, tool or harness change.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/ronny/skills/trajectory-review/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: agent trace review, eval flip analysis, trajectory review

## When to use

An agent task finishes, fails, or flips in an eval.

## Decide

Judge the path, not only the result; every finding names a fix.

## Inputs

Full trajectory with tool calls and outputs.

## Method

Walk the trajectory step by step; mark detours, repeated calls, assumptions never checked, and moments the right information was available but ignored; classify causes (prompt, tool design, missing context, model); propose one fix per cause and test it with a harness experiment.

## Expected artifact

A findings list mapped to fixes.

## Check

Re-running after fixes removes the detours.

## Failure clue

Fixes for symptoms of a single run, passing runs never reviewed.

## Provenance

MiniMax-AI/mcode-stack stacks/ronny/skills/trajectory-review/SKILL.md

## Links

- alternative to [Prune an agent harness from its failures](prune-an-agent-harness-from-its-failures.md) (`method:prune-an-agent-harness-from-its-failures`): covers passing runs and wasted round trips, not only failures
- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:review-an-agent-trajectory-into-harness-fixes provenance names 'minimax ai mcode stack'

## Linked from

- [Run a harness change as a one-variable experiment](run-a-harness-change-as-a-one-variable-experiment.md) (`method:run-a-harness-change-as-a-one-variable-experiment`) uses this
