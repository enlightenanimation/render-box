# Audit per-request context tax and tool budget

Method · `method:audit-per-request-context-tax-and-tool-budget`

Inventory everything injected into each request besides the user's message (system prompt, environment, skill list, tool definitions, reminders, tool results) and judge each for necessity, frequency, precision, position and cache impact; trim, defer behind tool search, or switch to programmatic calls.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/ronny/skills/context-tax-audit/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: cache impact, context tax, prompt bloat audit, tool budget, tool search

## When to use

An agent picks wrong tools, burns context on definitions or results, or misses cache.

## Decide

Keep only blocks that change decisions; volatile blocks go late; rarely used tools defer behind search.

## Inputs

Captured requests, tool catalog, token counts.

## Method

Capture real requests; list each injected block with size and how often it changes; mark unnecessary, imprecise or badly placed blocks; measure tool definition and result tokens; merge tools by user intent, defer rare ones, cap or summarise large results; re-measure.

## Expected artifact

An inventory with sizes and a change list.

## Check

Tokens per request and wrong-tool rate fall; cache hits hold or rise.

## Failure clue

A timestamp at the top of the prompt breaking the cache, dozens of near-duplicate tools.

## Provenance

MiniMax-AI/mcode-stack stacks/ronny/skills/{context-tax-audit,tool-budget-audit}/SKILL.md

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:audit-per-request-context-tax-and-tool-budget provenance names 'minimax ai mcode stack'
