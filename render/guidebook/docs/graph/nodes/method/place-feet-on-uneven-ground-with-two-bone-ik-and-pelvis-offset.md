# Place feet on uneven ground with two-bone IK and pelvis offset

Method · `method:place-feet-on-uneven-ground-with-two-bone-ik-and-pelvis-offset`

Raycast below each ankle, lower the pelvis by the largest needed drop, solve a two-bone IK per leg to the contact point, then aim the ankle to the ground normal.

- Source: https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/samples/foot_ik/README.md
- First published 2015-08-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/guillaumeblanc/ozz-animation)
- Also called: foot ik, ground alignment, look at ik, two bone ik
- 'two bone ik' also names, in rank order: `method:build-first-person-spellblade`

## When to use

An animated character walks on terrain that the clip was not authored for.

## Decide

Offset the pelvis first so both legs can reach; use a pole vector to keep knee direction.

## Inputs

Posed skeleton, ground raycast, leg joint chain.

## Method

Find ground under each foot; compute pelvis offset; solve two-bone IK for hip-knee-ankle; rotate ankle so the sole aligns with the ground normal; blend IK weight.

## Expected artifact

Feet planted on the surface without knee flips.

## Check

Ankle height equals ground height within tolerance; knee stays in its bend plane.

## Failure clue

Leg overstretch when pelvis is not lowered; knee popping near full extension.

## Provenance

guillaumeblanc/ozz-animation samples/foot_ik, two_bone_ik, look_at; media/doc/samples/foot_ik_ankle.svg

## Links

- part of [ozz-animation](../repo/guillaumeblanc--ozz-animation.md) (`repo:guillaumeblanc/ozz-animation`): method:place-feet-on-uneven-ground-with-two-bone-ik-and-pelvis-offset provenance names 'guillaumeblanc ozz animation'
