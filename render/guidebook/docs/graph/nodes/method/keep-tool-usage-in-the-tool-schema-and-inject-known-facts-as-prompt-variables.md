# Keep tool usage in the tool schema and inject known facts as prompt variables

Method · `method:keep-tool-usage-in-the-tool-schema-and-inject-known-facts-as-prompt-variables`

Write each tool's usage in its own schema description so it appears and disappears with the tool, and fill facts the harness already knows (model name, paths) from typed variables instead of hand-written prose.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/implemented/architecture/2026-07-05-prompt-variables-and-tool-guidance-ownership.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: prompt variables, system prompt drift, tool description placement

## When to use

A system prompt restates tool usage or runtime facts in hand-written sections that drift from the real tool set.

## Decide

Usage text goes in the tool schema description; facts come from per-agent variables; a section exists only for cross-tool guidance.

## Inputs

Tool definitions, the prompt section registry, per-agent options such as model name.

## Method

Move each tool's guidance into its schema description; delete duplicate persona copies; expose per-agent facts as named variables resolved at assembly; fail assembly on an unresolved variable.

## Expected artifact

An assembled prompt whose tool guidance and facts change with the tool set and agent options.

## Check

Snapshot the assembled prompt for a step that excludes a tool: its guidance must be absent; unresolved variable must fail.

## Failure clue

Guidance for a filtered-out tool still present, or the model cannot state its own model name.

## Provenance

https://github.com/deepseek-ai/deepseek-harness docs/core-guidelines/prompt.md; .agents/notes/implemented/architecture/2026-07-05-prompt-variables-and-tool-guidance-ownership.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:keep-tool-usage-in-the-tool-schema-and-inject-known-facts-as-prompt-variables provenance names 'deepseek ai deepseek harness'
