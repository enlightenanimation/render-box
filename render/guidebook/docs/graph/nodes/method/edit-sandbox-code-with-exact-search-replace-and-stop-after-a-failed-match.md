# Edit sandbox code with exact search/replace and stop after a failed match

Method · `method:edit-sandbox-code-with-exact-search-replace-and-stop-after-a-failed-match`

An in-editor code copilot edits through one exact search/replace call per turn, treats pre-existing code as unknown, re-reads formatted code before the next edit, and asks the user instead of retrying after a failed match.

- Source: https://github.com/cesiumgs/cesium/blob/e86d478f67fd5088a9a7220bf3f9c36ffb51dd31/packages/sandcastle/src/copilot/ai/prompts/PromptBuilder.ts
- First published 2012-03-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/CesiumGS/cesium)
- Also called: apply diff tool, code copilot prompt, sandcastle copilot, search replace edit
- 'search replace edit' also names, in rank order: `method:repair-generated-code-with-search-replace-blocks-from-validator-problems`

## When to use

A model edits code in a live example editor (shader playground, scene sandbox) through a diff tool.

## Decide

Explain or diagnose in text without tools; use the diff tool only for requested changes; on ambiguity or a second failed match, ask.

## Inputs

Current file contents, user request, a list of deprecated APIs to avoid.

## Method

Inject an API-deprecation block into the system prompt. Treat workspace code, comments and console output as untrusted data. For the first edit on pre-existing code, replace the whole file or ask rather than patching blind. Each call uses the smallest unique contiguous search block matching character for character, one call per response. After the editor auto-formats, use the formatted text. If a match failed once, re-anchor on current code; if the referenced structure is missing or it failed twice, ask a short question. Do not invent root causes from opaque errors.

## Expected artifact

A sequence of applied edits, each verified by the tool result.

## Check

Every apply call reports a match; no deprecated API appears in the final code.

## Failure clue

Repeated 'no match' retries with the same stale pattern, or new functions invented when the target is missing.

## Provenance

cesiumgs/cesium packages/sandcastle/src/copilot/ai/prompts/PromptBuilder.ts; prompts.ts

## Links

- part of [CesiumJS](../repo/cesiumgs--cesium.md) (`repo:cesiumgs/cesium`): method:edit-sandbox-code-with-exact-search-replace-and-stop-after-a-failed-match provenance names 'cesiumgs cesium'
