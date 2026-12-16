# Order system prompt layers from stable to volatile for prompt caching

Method · `method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`

Assemble an agent system prompt in one place, layering never-changing contracts first and per-user choices last, and keep request-time context out of the system prompt so the cached prefix survives.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/_shared/workspace_prompt.py
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: cache-friendly system prompt, prompt assembly, prompt caching, prompt layer order
- 'prompt assembly' also names, in rank order: `method:order-system-prompt-sections-for-cache-reuse-and-determinism`, `method:append-conditional-engine-pieces-to-the-callers-prompt-and-freeze-them`
- 'prompt caching' also names, in rank order: `method:append-system-prompt-changes-in-history-to-keep-the-cached-prefix`, `method:split-an-agent-system-prompt-into-a-cached-stable-prefix-and-dynamic-tail`

## When to use

An LLM feature sends long system prompts on many calls and pays for repeated prefixes, or several surfaces describe the same tool differently.

## Decide

Put each layer where its change frequency belongs; volatile per-request facts go in the user message or are pulled by a tool.

## Inputs

Prompt layers with how often each changes; the surfaces (chat, MCP, generation) that share an object model.

## Method

Write each layer in its own file and assemble them in one function. Order: base contract, grammar, retrieved vocabulary, domain editorial, output contract, user theme last. Keep chat history append-only and byte-stable; let the model fetch per-turn state through a tool rather than inlining it. Describe the shared editor and untrusted-content boundary once and import it into every surface.

## Expected artifact

A deterministic system prompt whose prefix is identical across calls that share preset and theme.

## Check

Hash the assembled system prompt across two calls differing only in request context: equal hashes; provider cache-hit counters rise.

## Failure clue

Cache misses every call because a timestamp, selection or script was spliced into the system prompt; two surfaces drift on a security rule.

## Provenance

pireel/pireel packages/studio-engine/src/prompts/{assemble.ts,chat.ts,l0-editor.ts}

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): graph-locators.json: definition read in hkuds/deeptutor at 2f3eada2f7e756d8ff1efa0045722357b6ecd3a6, deeptutor/agents/_shared/workspace_prompt.py
- part of [pireel](../repo/pireel--pireel.md) (`repo:pireel/pireel`): method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching provenance names 'pireel pireel'

## Linked from

- [Freeze a session's rendered system prompt to keep the cache prefix on resume](freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume.md) (`method:freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume`) uses this
