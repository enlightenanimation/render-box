# Prompt cache proven by cache-read tokens

Verifier · `verifier:prompt-cache-proven-by-cache-read-tokens`

Request-shape tests are not enough: a live repeat request must report non-zero cache-read input tokens before prompt caching is considered working for a provider.

- Source: https://github.com/ukgovernmentbeis/inspect_ai/blob/e7427351624c8cbdb093c01301649e9919a17323/CHANGELOG.md
- Also called: cache read tokens, prompt caching test

## Links

- part of [Inspect](../repo/ukgovernmentbeis--inspect_ai.md) (`repo:ukgovernmentbeis/inspect_ai`): verifier:prompt-cache-proven-by-cache-read-tokens locator names 'ukgovernmentbeis inspect ai'
- verifies [Keep a byte-stable prompt head for cache reuse](../method/keep-a-byte-stable-prompt-head-for-cache-reuse.md) (`method:keep-a-byte-stable-prompt-head-for-cache-reuse`): read in ukgovernmentbeis/inspect_ai at 521da184c8db: tests/model/providers/test_bedrock_prompt_cache.py names 'prompt cache'
