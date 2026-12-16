# Pin the deliverable findings first in context compaction

Method · `method:pin-the-deliverable-findings-first-in-context-compaction`

When an agent compacts its context, give the compaction prompt a ranked keep-list whose first, non-droppable entry is the deliverable itself (findings with file, line, evidence), and test the template for that section.

- Source: https://github.com/tencent/ai-infra-guard/blob/97755a63a24905acfab403dfca9ad5cd42d9d8c8/agent-scan/agent_scan/prompt/system/compact.md
- First published 2024-12-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tencent/AI-Infra-Guard)
- Also called: context compaction, keep findings on compaction, summary prompt priority

## When to use

A long-running agent must summarize its history to continue, and its output accumulates across the run.

## Decide

Rank what survives: deliverable first, then current task, errors with fixes, final code only, environment, decisions, todo.

## Inputs

The running transcript and the compaction prompt template.

## Method

Write the ranked list into the compaction prompt with a dedicated tagged section for the deliverable; add a regression test that loads the template and asserts the section and priority words are present.

## Expected artifact

A compacted context that still lists every finding verbatim enough to report.

## Check

Template test passes; after compaction, the count of findings equals the count before.

## Failure clue

Final report lists fewer results than were found mid-run.

## Provenance

AI-Infra-Guard agent-scan/mcp-scan/skill-scan compact.md and test_compact_prompt.py

## Links

- alternative to [Render old agent context into PNG frames for compaction](render-old-agent-context-into-png-frames-for-compaction.md) (`method:render-old-agent-context-into-png-frames-for-compaction`): Text compaction with a ranked keep-list instead of rendering history to images.
- part of [ai-infra-guard](../repo/tencent--ai-infra-guard.md) (`repo:tencent/ai-infra-guard`): method:pin-the-deliverable-findings-first-in-context-compaction provenance names 'ai infra guard'
