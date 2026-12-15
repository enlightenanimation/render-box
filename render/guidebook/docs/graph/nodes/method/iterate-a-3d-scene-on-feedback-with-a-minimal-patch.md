# Iterate a 3D scene on feedback with a minimal patch

Method · `method:iterate-a-3d-scene-on-feedback-with-a-minimal-patch`

Read the current scene state, then answer feedback with the smallest set of updates, preferring field updates over delete-and-recreate, leaving unrelated nodes untouched, bundling edits into one undo step and re-verifying.

- Source: https://github.com/pascalorg/editor/blob/a0760e52f2de55944202a1d5e43e2fe1ba66b71a/packages/mcp/src/prompts/iterate-on-feedback.ts
- First published 2025-10-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pascalorg/editor)
- Also called: feedback iteration, minimal diff edit, scene patch

## When to use

A person comments on an existing generated scene and wants a change.

## Decide

Minimum diff: update in place, never rebuild what exists.

## Inputs

Current scene resource; feedback text.

## Method

Read the scene. Map the feedback to the nodes it names. Emit one patch with updates (not create+delete pairs) and semantic tools where they fit. Verify multi-room changes and report what was checked and the scene URL.

## Expected artifact

One patch and an updated scene.

## Check

Untouched nodes keep their ids and fields; verifier is clean.

## Failure clue

Scene recreated from scratch, losing manual edits; ids changing for nodes the feedback never named.

## Provenance

pascalorg/editor packages/mcp/src/prompts/iterate-on-feedback.ts @a0760e52

## Links

- part of [Pascal Editor](../repo/pascalorg--editor.md) (`repo:pascalorg/editor`): method:iterate-a-3d-scene-on-feedback-with-a-minimal-patch provenance names 'pascalorg editor'
