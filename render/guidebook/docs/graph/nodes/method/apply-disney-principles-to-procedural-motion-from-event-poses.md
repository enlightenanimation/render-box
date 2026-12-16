# Apply animation principles to procedural motion from event poses

Method · `method:apply-disney-principles-to-procedural-motion-from-event-poses`

Treat simulation and interpolation as inputs: state the action, rank primary and secondary motion, block event poses, then pick only the principles that fix the perceived problem, deriving overlap and effects from one deterministic state evaluator.

- Source: https://github.com/vibe-motion/skills/blob/f558ec411484b7b20893dff0a1d4408dd386044c/disney-animation-rule-skill/SKILL.md
- First published 2026-03-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/vibe-motion/skills)
- Also called: 12 principles, anticipation follow through, disney principles code, procedural animation feel
- '12 principles' also names, in rank order: `repo:dylantarre/animation-principles`

## When to use

Code-driven motion looks stiff, weightless or unclear even when physically correct.

## Decide

Use the smallest set of principles that fixes the problem; remove effects that hide weak poses.

## Inputs

Scene code, renderer, the action to improve.

## Method

Write the action in one sentence (subject, intent, force, destination, feeling); rank actions; block poses (rest, anticipation, launch, passing, apex, impact, settle); choose principles; write one evaluator from time and inputs; derive squash, overlap and accents from the primary motion; tune spacing at representative frames; review the whole.

## Expected artifact

Revised motion code with a pose timeline.

## Check

Frame strip shows readable poses and spacing; motion reads correctly with effects off.

## Failure clue

Every principle applied everywhere, particle effects masking a bad silhouette.

## Provenance

vibe-motion/skills disney-animation-rule-skill/SKILL.md

## Links

- alternative to [Block body animation from beats with support and reading criteria](block-body-animation-from-beats-with-support-and-reading-criteria.md) (`method:block-body-animation-from-beats-with-support-and-reading-criteria`): general engineering rules for code-driven motion in any medium, not only bodies
- part of [Vibe Motion Skills](../repo/vibe-motion--skills.md) (`repo:vibe-motion/skills`): method:apply-disney-principles-to-procedural-motion-from-event-poses provenance names 'vibe motion skills'

## Linked from

- [Vectorise a raster logo by a complexity ladder, then animate to a final-frame contract](vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame.md) (`method:vectorize-a-raster-logo-by-complexity-ladder-then-animate-to-its-final-frame`) uses this
