# Freeze a session's rendered system prompt to keep the cache prefix on resume

Method · `method:freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume`

Record the system blocks a session actually sent and resend them on cold resume, so a new agent version does not change every old session's cache prefix; keep per-process facts out of those blocks.

- Source: https://github.com/zai-org/zcode/blob/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/docs/design/v2/loop/prompt-snapshot.md
- First published 2026-09-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/zai-org/ZCode)
- Also called: cold resume cache, prompt cache prefix, prompt snapshot, stable system prompt contract, system prompt snapshot
- 'prompt snapshot' also names, in rank order: `verifier:system-prompt-byte-budget-snapshot`

## When to use

A long-lived agent session can be resumed after the harness code changed, and provider prompt caching matters.

## Decide

Snapshot the system blocks only (not tools, which change as MCP servers connect); reuse the snapshot only for the same provider and model id; clear it at compaction.

## Inputs

Main-session system blocks, provider id and model id, a per-session store.

## Method

1) On first request with no snapshot, store the rendered system messages with the model identity in a session row. 2) On resume, load it; a bad or missing row counts as none and never blocks restore. 3) Send the stored blocks when the model matches; render fresh otherwise. 4) Move values that differ per process (surface, rollout switches, output dirs) into a separate environment announcement so they never enter the frozen blocks. 5) Write a tombstone at compaction so the next request records anew.

## Expected artifact

A per-session snapshot row and byte-identical system blocks across resumes.

## Check

Diff the system bytes of a resumed request against the first request: identical; cache-read tokens appear on the first resumed call.

## Failure clue

Cache misses after every CLI upgrade; a snapshot reused for another model; per-launch values leaking into the frozen text.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/docs/design/v2/loop/prompt-snapshot.md ; system-prompt-contract.md

## Links

- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume provenance names 'zai org zcode'
- uses [Order system prompt layers from stable to volatile for prompt caching](order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching.md) (`method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`): method:freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume trigger names 'prompt caching'
