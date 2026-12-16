# Loop fresh agents until a round reports the goal met (Ralph loop)

Method · `method:loop-fresh-agents-until-a-round-reports-the-goal-met`

Run the same goal in rounds, each with a fresh agent and clean context that reads the state left on disk, and stop when a round reports the goal met.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/experimental/ralph-bundle/docs/DETAIL.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: fresh agent rounds, ralph loop, ralph wiggum

## When to use

A long task outgrows one context window or an agent stalls or drifts over many turns.

## Decide

Restart with a fresh agent each round instead of compacting; keep progress only in files and the goal statement.

## Inputs

A goal statement, a workspace whose files carry progress, a done criterion the agent reports.

## Method

Start round one with the goal. When the agent ends, start a new agent with the same goal and the current workspace. Each round reads the files, continues, and reports whether the goal is met. Stop on a met report or a round cap.

## Expected artifact

A sequence of rounds ending with one that reports the goal met.

## Check

Verify the done report against an external check (tests, measure ops) rather than trusting the claim.

## Failure clue

Endless rounds: the done criterion is vague or unmeasurable; repeated work: progress was kept in chat rather than in files.

## Provenance

https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/experimental/ralph-bundle/docs/DETAIL.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:loop-fresh-agents-until-a-round-reports-the-goal-met provenance names 'deepseek ai deepseek harness'

## Linked from

- [Author a multi-agent workflow script with fresh eyes, typed results and command gates](author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates.md) (`method:author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates`) alternative to this
