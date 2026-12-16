# Keep a byte-stable prompt head for cache reuse

Method · `method:keep-a-byte-stable-prompt-head-for-cache-reuse`

Put everything shared by a strategy version, task type and execution profile into a canonical prompt head serialised with exactly one legal encoding, keep per-turn facts after it, and record which named input changed whenever the stable prefix drifts.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/apps/daemon/src/prompts/stable-sections.ts
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: canonical xml prompt, prompt cache, stable prefix
- 'prompt cache' also names, in rank order: `method:mark-the-static-prompt-prefix-for-provider-caching`, `method:name-a-late-tool-conditionally-in-a-stable-system-prompt`

## When to use

Long agent sessions re-send large system prompts and lose provider prompt caching, raising latency and cost.

## Decide

Hash and attribute composer inputs rather than slicing the composed text; canonical XML with CDATA text and a literal parser that fails closed on any other form.

## Inputs

Core prompt, session skills, active stages, per-turn request facts.

## Method

1) Split the prompt into a cache-stable head and a per-turn tail. 2) Serialise the head deterministically (fixed attribute order, CDATA text). 3) On each turn compute digests of each named input; if the head changed, resend it and log which input changed. 4) Reuse the session when the head is unchanged.

## Expected artifact

A prompt bundle whose head bytes are identical across turns and tasks of the same profile, plus drift attribution records.

## Check

Serialise, parse, re-serialise: bytes identical; cache-miss logs name an input rather than 'prompt changed'.

## Failure clue

Locale or timestamp text inside the head; time to first token stays high on follow-up turns.

## Provenance

nexu-io/open-design packages/contracts/src/prompts/{od-next-prompt-bundle-v2,canonical-xml}.ts, apps/daemon/src/prompts/stable-sections.ts, specs/change/.../amr-latency-session-reuse-prompt-cache.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:keep-a-byte-stable-prompt-head-for-cache-reuse provenance names 'nexu io open design'

## Linked from

- [Prompt cache proven by cache-read tokens](../verifier/prompt-cache-proven-by-cache-read-tokens.md) (`verifier:prompt-cache-proven-by-cache-read-tokens`) verifies this
