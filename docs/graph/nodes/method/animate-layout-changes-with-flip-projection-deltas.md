# Animate layout changes with FLIP projection deltas

Method · `method:animate-layout-changes-with-flip-projection-deltas`

Snapshot an element's box before a layout change, measure it after, compute the transform that makes it appear in the old place, and animate that transform to identity, correcting nested scale distortion through a projection tree.

- Source: https://github.com/motiondivision/motion/blob/a0edfa4242aa3571eaea010e258e702117a1be6e/.claude/overviews/projection.md
- First published 2018-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/motiondivision/motion)
- Also called: flip animation, framer motion layout, layout animation, shared element transition
- 'shared element transition' also names, in rank order: `method:animate-ui-state-changes-with-native-view-transitions`

## When to use

UI elements change position or size and must move smoothly without animating layout properties.

## Decide

Animate transforms only; build the delta tree so children correct for parent scale.

## Inputs

Element boxes before and after, parent chain.

## Method

Measure the old box, let layout change, measure the new box, compute per-axis translate and scale deltas, apply them, then animate deltas to zero each frame while correcting children and border radius for the accumulated scale.

## Expected artifact

Smooth layout transitions at frame rate.

## Check

Elements land exactly on their new boxes; no layout recalculation during animation.

## Failure clue

Distorted children or text during scale; measurement taken while a previous animation runs.

## Provenance

motiondivision/motion .claude/overviews/projection.md

## Links

- part of [Motion](../repo/motiondivision--motion.md) (`repo:motiondivision/motion`): method:animate-layout-changes-with-flip-projection-deltas provenance names 'motiondivision motion'
