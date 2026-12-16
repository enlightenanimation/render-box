# Cached prompt prefix byte-identical across turns

Verifier · `verifier:cached-prompt-prefix-byte-identical-across-turns`

Tests that render the system prompt and shared trace for several turns or several questions of one turn and assert the cached prefix bytes are identical, with per-turn state (output folder, question index) only after the prefix.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/_shared/workspace_prompt.py
- Also called: cache breakpoint test, prefix stability, prompt cache layout test

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/agents/_shared/workspace_prompt.py
