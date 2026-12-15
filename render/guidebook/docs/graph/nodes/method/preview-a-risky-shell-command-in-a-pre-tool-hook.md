# Preview a risky shell command in a pre-tool hook

Method · `method:preview-a-risky-shell-command-in-a-pre-tool-hook`

Before an agent runs a shell command, match it against a list of destructive patterns (recursive delete, hard reset, clean, force push) and show what it would change so a person can stop it.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/experimental/claude-code-mods/examples/blast-radius/hooks/blast-radius.mjs
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: blast radius, dangerous command guard, pre tool hook
- 'blast radius' also names, in rank order: `method:carry-a-requirement-from-verifiable-expected-effect-to-evidenced-outcome`, `method:check-the-blast-radius-before-shipping`

## When to use

An agent runs shell commands in a real workspace and destructive commands must be caught before they run.

## Decide

Classify by pattern in a tool-call hook and measure the affected files before execution, rather than after.

## Inputs

The pending shell command, the working tree.

## Method

Register a hook on tool calls. Match the command against patterns for recursive delete, hard reset, git clean and force push. For a match, measure what would be touched (file counts, uncommitted changes) and show it in a pane before letting the call proceed.

## Expected artifact

A warning with the risk kind and the affected scope, shown before the command runs.

## Check

Run each listed command in a scratch repo and confirm the hook fires and the counts match what the command removes.

## Failure clue

Hook silent on a destructive command: flag order or combined short flags not covered by the pattern.

## Provenance

https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/experimental/claude-code-mods/examples/blast-radius/

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:preview-a-risky-shell-command-in-a-pre-tool-hook provenance names 'deepseek ai deepseek harness'
