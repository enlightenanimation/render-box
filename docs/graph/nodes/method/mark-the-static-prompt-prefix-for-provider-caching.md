# Mark the static prompt prefix for provider prompt caching

Method · `method:mark-the-static-prompt-prefix-for-provider-caching`

When relaying Anthropic-style requests that carry no cache markers, mark the last tool and last system block (and in multi-turn, the latest message) so repeated rollouts reuse the cached prefix; never override a caller's marker.

- Source: https://github.com/PrimeIntellect-ai/verifiers/blob/c3d7642acaa0b76adc3ed2c0f7ed08990183b35d/verifiers/v1/clients/prompt_cache.py
- First published 2025-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/PrimeIntellect-ai/verifiers)
- Also called: cache_control, prompt cache, rollout cost
- 'prompt cache' also names, in rank order: `method:keep-a-byte-stable-prompt-head-for-cache-reuse`, `method:name-a-late-tool-conditionally-in-a-stable-system-prompt`

## When to use

Many rollouts share the same system prompt and tools through a gateway that does no implicit caching.

## Decide

Inject markers only when none exist in positions the provider honours; default to the short cache, long only on request.

## Inputs

The request body, its dialect, the base URL.

## Method

Scan only honoured positions (top level, system, message content blocks) for existing markers, ignoring look-alike keys inside tool inputs or schemas. If none, copy the body and mark the last tool and last system block; for multi-turn also the latest message. Leave TTL unset unless long retention is configured.

## Expected artifact

A request copy with cache markers on the static prefix.

## Check

Tests: original body unchanged, markers on tools and system only for one-shot, caller markers win.

## Failure clue

Markers placed on the dynamic user turn; a cache_control key inside a JSON schema mistaken for a marker.

## Provenance

PrimeIntellect-ai/verifiers verifiers/v1/clients/prompt_cache.py @c3d7642

## Links

- part of [verifiers](../repo/willccbb--verifiers.md) (`repo:willccbb/verifiers`): method:mark-the-static-prompt-prefix-for-provider-caching provenance names 'verifiers'
