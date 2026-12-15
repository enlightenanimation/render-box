# Build design files top-down with placeholders and returned ids

Method · `method:build-design-files-top-down-with-placeholders-and-returned-ids`

When an agent writes into a design tool by script, inspect existing conventions first, create the skeleton with placeholder sections, fill sections in retry-safe batches, and return node ids from every call.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/plugins/figma/skills/figma-use/SKILL.md
- First published 2025-04-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/opencode)
- Also called: design system build, figma script, figma use, use_figma

## When to use

An agent must create or edit screens, components, slides or boards in Figma through script execution.

## Decide

Choose call boundaries for recoverability, not for per-section validation; reuse library components and variables before drawing new ones.

## Inputs

Target file, existing components, variables and styles, the page or view to build.

## Method

Run a read-only script to list pages, components, variables and naming. Create the wrapper frame and sections marked as placeholders. Populate related sections in one call when safe to retry, then clear their placeholder flag. Return created ids and pass them to later calls. Screenshot the result and fix what looks wrong.

## Expected artifact

A design file that matches existing conventions with no leftover placeholders.

## Check

Inline node screenshot after each batch; ids returned for every created node.

## Failure clue

Duplicate nodes after a retried call, icons rebuilt from primitives, raw colours instead of bound variables.

## Provenance

anomalyco/opencode packages/plugins/figma/skills/{figma-use,figma-generate-design,figma-generate-library}

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`): method:build-design-files-top-down-with-placeholders-and-returned-ids provenance names 'anomalyco opencode'
- uses [Figma](../tool/figma.md) (`tool:figma`): method:build-design-files-top-down-with-placeholders-and-returned-ids trigger names 'figma'
