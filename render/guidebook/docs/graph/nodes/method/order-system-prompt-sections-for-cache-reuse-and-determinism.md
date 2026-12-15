# Order system-prompt sections for cache reuse and determinism

Method · `method:order-system-prompt-sections-for-cache-reuse-and-determinism`

Assemble prompt text and tool schemas through one service with named, sparse, unique section ranks; break ties by name, and put machine-specific facts after reusable instructions so the cached prefix stays shared.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/archived/architecture/2026-08-25-sparse-first-party-prompt-section-orders.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: prompt assembly, prompt caching prefix, system prompt order
- 'prompt assembly' also names, in rank order: `method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`, `method:append-conditional-engine-pieces-to-the-callers-prompt-and-freeze-them`

## When to use

Many plugins or skills each contribute a section of an agent system prompt, or prompt-cache hit rates and snapshot tests are unstable.

## Decide

Give every first-party section a named rank from one table, spaced so insertions fit; sort equal ranks by name, never by registration order; keep identity first and cwd, URLs and paths last.

## Inputs

The list of prompt sections and tools each contributor adds; which facts vary per user or machine.

## Method

Route both prompt sections and tool schemas through one assembly step that plugins can rewrite. Allocate ranks centrally (gaps of ten or more) and have contributors ask for their rank by name. Sort by rank, then by code-unit name. Place the broadest-obligation tool (shell) before narrower tool guidance. Move per-machine facts into a suffix after all reusable instructions.

## Expected artifact

A byte-identical system prompt prefix for every user of the same model and composition, and the same assembly under any plugin load order.

## Check

Assemble the prompt under two plugin activation orders and on two machines; the reusable prefix must match byte for byte.

## Failure clue

Request headers or snapshot prompts differ between clean runs: two sections share a rank; cache misses early in the prompt: a path or URL sits before the reusable text.

## Provenance

https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/archived/architecture/2026-08-25-sparse-first-party-prompt-section-orders.md https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/archived/bug-fix/2026-09-06-environment-prompt-suffix.md https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/archived/architecture/2026-06-11-tool-schemas-in-prompt-assembly.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:order-system-prompt-sections-for-cache-reuse-and-determinism provenance names 'deepseek ai deepseek harness'

## Linked from

- [Append system-prompt changes in history to keep the cached prefix](append-system-prompt-changes-in-history-to-keep-the-cached-prefix.md) (`method:append-system-prompt-changes-in-history-to-keep-the-cached-prefix`) uses this
