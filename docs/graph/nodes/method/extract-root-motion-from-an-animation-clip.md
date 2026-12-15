# Extract root motion from an animation clip

Method · `method:extract-root-motion-from-an-animation-clip`

Split the root's travel out of a clip into a separate motion track so the character's world transform moves by it while the clip plays in place, allowing looping and blending of locomotion.

- Source: https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/CHANGES.md
- First published 2015-08-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/guillaumeblanc/ozz-animation)
- Also called: in place animation, root motion
- 'root motion' also names, in rank order: `method:rig-2-5d-characters-with-ik-gaits-and-grip-checks-in-eight-facings`

## When to use

Locomotion clips must loop, blend or be driven by gameplay without sliding.

## Decide

Choose which root components (translation axes, yaw) to extract; keep the rest in the clip.

## Inputs

Animation with root travel.

## Method

Extract root motion offline; play the in-place clip; accumulate the motion track into the character transform each frame, including across loops and blends.

## Expected artifact

In-place clip plus a root motion track.

## Check

Character world path equals the original root path; no foot sliding at loop points.

## Failure clue

Loop seam jumps when accumulated motion is reset.

## Provenance

guillaumeblanc/ozz-animation samples/motion_extraction, motion_playback, motion_blend

## Links

- part of [ozz-animation](../repo/guillaumeblanc--ozz-animation.md) (`repo:guillaumeblanc/ozz-animation`): method:extract-root-motion-from-an-animation-clip provenance names 'guillaumeblanc ozz animation'
