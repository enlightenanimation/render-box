# Append system-prompt changes in history to keep the cached prefix

Method · `method:append-system-prompt-changes-in-history-to-keep-the-cached-prefix`

Store system instructions as ordinary history messages; when a section changes, append only the changed section text later in the conversation instead of rewriting the leading prompt, so the provider prefix cache survives.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/implemented/architecture/2026-09-02-system-prompt-as-surface-node.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: in-history system update, prefix cache, prompt caching, system prompt replacement
- 'prompt caching' also names, in rank order: `method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`, `method:split-an-agent-system-prompt-into-a-cached-stable-prefix-and-dynamic-tail`

## When to use

A long agent session changes its tools, plan mode, persona or model mid-run and each change would rebuild the whole system prompt.

## Decide

Keep unchanged instructions where they are; append changed sections with an explicit notice; keep process-specific values (paths, URLs) in a runtime-context message, not the prompt.

## Inputs

Named prompt sections with stable order, the session log, the committed section state.

## Method

Make the first system message node 0 of the log; on each request compare canonical section text with committed state; write only new, changed or retired sections as later system messages; rebuild from current sources only at compaction.

## Expected artifact

A request history whose leading tokens stay identical across instruction changes.

## Check

Replay a session with a tool change and confirm the prefix before the change is byte-identical and token accounting includes every retained system message.

## Failure clue

Cache hit rate drops to zero after any setting change; a URL or checkout path inside the prompt changes per process.

## Provenance

https://github.com/deepseek-ai/deepseek-harness .agents/notes/implemented/feature/2026-09-02-in-history-system-prompt-replacement.md; packages/core/system-prompt/README.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:append-system-prompt-changes-in-history-to-keep-the-cached-prefix provenance names 'deepseek ai deepseek harness'
- uses [Order system-prompt sections for cache reuse and determinism](order-system-prompt-sections-for-cache-reuse-and-determinism.md) (`method:order-system-prompt-sections-for-cache-reuse-and-determinism`): read in deepseek-ai/deepseek-harness at da0d9842537f: .agents/notes/implemented/architecture/2026-09-02-system-prompt-as-surface-node.md names 'prompt assembly'
