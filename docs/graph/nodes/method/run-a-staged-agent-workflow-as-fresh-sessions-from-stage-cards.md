# Run a staged agent workflow as fresh sessions from stage cards

Method · `method:run-a-staged-agent-workflow-as-fresh-sessions-from-stage-cards`

Compile a long skill once into per-stage cards with a strong model, then run each stage in a fresh small headless session driven by a shell script, with all state on disk.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/tao-token-efficient-execution/SKILL.md
- Licence: Apache-2.0
- Also called: fresh session per stage, stage cards, token efficient agents

## When to use

A multi-stage agent workflow repeats often, token cost matters, or the target model has a small context.

## Decide

Use one long conversation only for one-off exploration; repeated runs go through cards.

## Inputs

skill text, headless agent harness with tool interception, stage list

## Method

Compile stage cards (inputs, actions, outputs, checks); a bash driver launches one session per card; each session reads state files, does one stage, writes state; the driver checks outputs before the next card.

## Expected artifact

card pack, driver script, on-disk run state

## Check

Same outputs as the long-conversation run with lower token use and peak context (reported 74-91% fewer tokens).

## Failure clue

Stage needing history not written to disk.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/tao-token-efficient-execution/SKILL.md

## Links

- alternative to [Render old agent context into PNG frames for compaction](render-old-agent-context-into-png-frames-for-compaction.md) (`method:render-old-agent-context-into-png-frames-for-compaction`): both cut context cost of long agent runs
- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
