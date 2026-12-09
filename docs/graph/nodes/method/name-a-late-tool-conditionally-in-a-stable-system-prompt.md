# Name a late tool conditionally in a stable system prompt

Method · `method:name-a-late-tool-conditionally-in-a-stable-system-prompt`

When a tool may appear late or never, the system prompt mentions it in a condition the model can check, so the prompt text never changes.

- Source: https://github.com/anthropics/claude-code
- Also called: conditional tool mention, prompt cache, system prompt hint

## When to use

A plugin adds a tool whose availability varies per session.

## Decide

Write the hint as "if a tool named X is available, use it when ..." rather than inserting it on availability.

## Inputs

Tool name and when it helps.

## Method

Add one fixed conditional sentence to the system prompt.

## Expected artifact

A constant system prompt that still steers tool use.

## Check

Prompt bytes identical across sessions with and without the tool.

## Failure clue

Prompt text that changes per session, breaking caching.

## Provenance

anthropics/claude-code mods/easel/hooks/core/call/system-prompt-hint.ts

## Links

- part of [Claude Code](../repo/anthropics--claude-code.md) (`repo:anthropics/claude-code`)
