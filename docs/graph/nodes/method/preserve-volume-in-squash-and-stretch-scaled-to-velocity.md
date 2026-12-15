# Preserve volume in squash and stretch and scale it to velocity

Method · `method:preserve-volume-in-squash-and-stretch-scaled-to-velocity`

Deform so the object widens when it squashes and narrows when it stretches, with amount matched to speed and material elasticity (even rigid objects get one or two percent), stretch for anticipation and ripple squash into follow-through.

- Source: https://github.com/dylantarre/animation-principles/blob/83597134ba8ff59838270f94d7ac7282ffa3b54d/skills/11-by-principle-focus/squash-stretch-mastery/SKILL.md
- First published 2025-12-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/dylantarre/animation-principles)
- Also called: squash and stretch, volume preservation

## When to use

Bounces, impacts or elastic motion feel rigid or dead.

## Decide

High elasticity for rubber and cartoons, medium for faces and cloth, low but nonzero for wood and metal.

## Inputs

Motion path and speeds.

## Method

Compute squash on impact and stretch at peak speed; keep the scale product constant; align stretch to the velocity direction; add follow-through on secondary parts.

## Expected artifact

A deformation curve tied to the motion.

## Check

Area or volume stays constant across frames.

## Failure clue

Objects appear to grow or shrink instead of deforming.

## Provenance

https://github.com/dylantarre/animation-principles/blob/83597134ba8ff59838270f94d7ac7282ffa3b54d/skills/11-by-principle-focus/squash-stretch-mastery/SKILL.md

## Links

- part of [animation-principles](../repo/dylantarre--animation-principles.md) (`repo:dylantarre/animation-principles`): method:preserve-volume-in-squash-and-stretch-scaled-to-velocity provenance names 'dylantarre animation principles'
