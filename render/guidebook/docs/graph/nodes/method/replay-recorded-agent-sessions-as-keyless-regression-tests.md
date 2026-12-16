# Replay recorded agent sessions as keyless regression tests

Method · `method:replay-recorded-agent-sessions-as-keyless-regression-tests`

Record one real agent session per scenario, normalise volatile ids and prompt bodies into tokens, then replay it offline through the shipped profile and compare persisted output and the final workspace with committed expectations.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/snapshots/AGENTS.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: cassette test, llm replay, record and replay agent, session snapshot test

## When to use

An agent harness, prompt or tool change must be checked without paying for model calls or depending on model randomness.

## Decide

Replay the committed model responses through the real entry point; record again only deliberately with a key and review every diff.

## Inputs

A shipped agent profile, scenario patches, a workspace seed, recorded session JSONL with model turns.

## Method

Start the process only through the public CLI profile. Feed the recorded model turns back in place of the provider (a replay or mock server). Normalise volatile identities into relationship-preserving tokens and replace system prompts and tool schemas with tokens backed by one readable sidecar. Keep older format generations; replay picks the newest. For scenarios that change files, commit the full expected workspace as an independent oracle.

## Expected artifact

Replayed session JSONL equal to the committed one, plus a final workspace equal to workspace.expected.

## Check

Replay runs with no writes and no key; any difference in persisted session, prompt sidecar, protocol or workspace fails.

## Failure clue

Snapshot results differ between runs of the same code: look for order that depends on plugin activation or for unnormalised ids; model prose saying a file changed is not proof that it did.

## Provenance

https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/snapshots/AGENTS.md https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/test-support/llm-replay https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/test-support/session-snapshot

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:replay-recorded-agent-sessions-as-keyless-regression-tests provenance names 'deepseek ai deepseek harness'

## Linked from

- [Recorded agent session replay](../verifier/recorded-agent-session-replay.md) (`verifier:recorded-agent-session-replay`) verifies this
