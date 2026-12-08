# Specialize one baseline harness prompt per model family

Method · `method:specialize-a-baseline-harness-prompt-per-model-family`

Keep one baseline agent system prompt holding harness rules, let each model family override or append to it, and inject tool-specific guidance only for tools the session actually has.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/core/src/plugin/system-prompt/AGENTS.md
- Also called: model family prompt override, per-model system prompt, tool guidance placeholder

## When to use

An agent harness serves several model families that need different tone or behaviour rules but share the same harness contract.

## Decide

Override the whole prompt only for families that need a different voice; append a short block for families that only need a tweak; never fork the harness rules.

## Inputs

Baseline prompt text, per-family override or append files, the session's tool list.

## Method

Write the harness rules (how harness messages, background results and parallel tool calls are marked) once in the baseline. Put a placeholder where tool guidance goes and fill it from the live tool list (shell, write, edit each add their own lines). Map model ids to an override file or an append block. When a harness rule changes, update every override in the same change.

## Expected artifact

A rendered system prompt per session with no unfilled placeholder and only guidance for present tools.

## Check

A unit test renders the prompt for a tool set and asserts the placeholder is gone and a tool-specific line is present.

## Failure clue

An override still describes an old harness tag, or guidance mentions a tool the session lacks.

## Provenance

anomalyco/opencode packages/core/src/plugin/system-prompt/*, packages/core/src/session/system-prompt.ts

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`)
- uses [Order system prompt layers from stable to volatile for prompt caching](order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching.md) (`method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`)
