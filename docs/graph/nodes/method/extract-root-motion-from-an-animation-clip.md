# Extract root motion from an animation clip

Method · `method:extract-root-motion-from-an-animation-clip`

Split the root's travel out of a clip into a separate motion track so the character's world transform moves by it while the clip plays in place, allowing looping and blending of locomotion.

- Source: https://github.com/guillaumeblanc/ozz-animation
- Also called: in place animation, root motion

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

- part of [ozz-animation](../repo/guillaumeblanc--ozz-animation.md) (`repo:guillaumeblanc/ozz-animation`)
