# Digest a long history serially with carry-forward blocks

Method · `method:digest-a-long-history-serially-with-carry-forward-blocks`

Split a long project timeline into fixed periods (ISO weeks) and run one fresh subagent per period in order; each writes its chapter and a short carry-forward block that the next one reads, so continuity survives without one huge context.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/weekly-digests/SKILL.md
- Also called: carry forward, serial subagents, timeline report, weekly digest

## When to use

A narrative report must cover months of logged work that cannot fit one context window.

## Decide

Serial subagents with an explicit hand-over block instead of parallel chunks that lose continuity.

## Inputs

Exported timeline of observations with dates; a period size.

## Method

1) Export the full timeline and split it into one file per period. 2) Run subagent 1 on period 1; it writes the chapter plus a carry-forward block (open threads, names, running counts). 3) Each next subagent reads its period file and the previous carry-forward block only. 4) Concatenate chapters; optionally a final pass writes the overview from the carry-forward blocks.

## Expected artifact

One chapter per period plus an index, consistent in names and open threads.

## Check

Every period with data has a chapter; threads opened in one chapter are resolved or carried in later blocks.

## Failure clue

Chapters that contradict each other or restart threads, a sign the carry-forward block was skipped or too thin.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/weekly-digests/SKILL.md ; https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/timeline-report/SKILL.md

## Links

- alternative to [Write a structured handoff before resetting agent context](write-a-structured-handoff-before-resetting-agent-context.md) (`method:write-a-structured-handoff-before-resetting-agent-context`): applies the hand-over block between consecutive subagents over a dated corpus
- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`)
