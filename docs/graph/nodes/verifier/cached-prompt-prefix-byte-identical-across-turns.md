# Cached prompt prefix byte-identical across turns

Verifier · `verifier:cached-prompt-prefix-byte-identical-across-turns`

Tests that render the system prompt and shared trace for several turns or several questions of one turn and assert the cached prefix bytes are identical, with per-turn state (output folder, question index) only after the prefix.

- Also called: cache breakpoint test, prefix stability, prompt cache layout test

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`)
- verifies [Order system prompt layers from stable to volatile for prompt caching](../method/order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching.md) (`method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`)
