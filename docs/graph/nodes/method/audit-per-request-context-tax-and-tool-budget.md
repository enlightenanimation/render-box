# Audit per-request context tax and tool budget

Method · `method:audit-per-request-context-tax-and-tool-budget`

Inventory everything injected into each request besides the user's message (system prompt, environment, skill list, tool definitions, reminders, tool results) and judge each for necessity, frequency, precision, position and cache impact; trim, defer behind tool search, or switch to programmatic calls.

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

- alternative to [Order system prompt layers from stable to volatile for prompt caching](order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching.md) (`method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`): audits every injected block and tool cost, not only layer order
- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`)
