# Implement design motion from exported keyframe snippets

Method · `method:implement-design-motion-from-exported-keyframe-snippets`

Translate an animated design into code by using the design tool's generated CSS or motion snippets directly, falling back to keyframe data only when no snippet exists, and driving grouped nodes from one shared timeline.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/plugins/figma/skills/figma-implement-motion/SKILL.md
- First published 2025-04-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/opencode)
- Also called: design animation to code, keyframes to css

## When to use

A design handed over for implementation contains animation.

## Decide

Snippet first, keyframe tracks second, natural-language summary last; never re-derive timing from sibling order.

## Inputs

Static design context, motion context per animated node, timeline cohorts.

## Method

Fetch the static structure, then the motion context recursively. Use the returned CSS keyframes or motion-library string as is. For nodes sharing a cohort, run one lifecycle with the cohort's duration and loop mode. Merge motion onto the matching elements by node id, with the fallback id for component instances.

## Expected artifact

Running animation in the target framework matching the design's timing.

## Check

Play the coded animation beside the design preview at the same duration and loop mode.

## Failure clue

Members of one cohort drift apart, or a regenerated keyframe set differs from the exported snippet.

## Provenance

anomalyco/opencode packages/plugins/figma/skills/{figma-implement-motion,figma-use-motion}

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`): method:implement-design-motion-from-exported-keyframe-snippets provenance names 'anomalyco opencode'
- uses [Figma](../tool/figma.md) (`tool:figma`): method:implement-design-motion-from-exported-keyframe-snippets provenance names 'figma'
