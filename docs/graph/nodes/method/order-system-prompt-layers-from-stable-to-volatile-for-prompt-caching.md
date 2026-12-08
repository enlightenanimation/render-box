# Order system prompt layers from stable to volatile for prompt caching

Method · `method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`

Assemble an agent system prompt in one place, layering never-changing contracts first and per-user choices last, and keep request-time context out of the system prompt so the cached prefix survives.

- Also called: cache-friendly system prompt, prompt assembly, prompt caching, prompt layer order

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

- part of [pireel](../repo/pireel--pireel.md) (`repo:pireel/pireel`)

## Linked from

- [Audit per-request context tax and tool budget](audit-per-request-context-tax-and-tool-budget.md) (`method:audit-per-request-context-tax-and-tool-budget`) alternative to this
- [Freeze a session's rendered system prompt to keep the cache prefix on resume](freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume.md) (`method:freeze-a-sessions-rendered-system-prompt-to-keep-the-cache-prefix-on-resume`) uses this
- [Specialize one baseline harness prompt per model family](specialize-a-baseline-harness-prompt-per-model-family.md) (`method:specialize-a-baseline-harness-prompt-per-model-family`) uses this
- [Cached prompt prefix byte-identical across turns](../verifier/cached-prompt-prefix-byte-identical-across-turns.md) (`verifier:cached-prompt-prefix-byte-identical-across-turns`) verifies this
