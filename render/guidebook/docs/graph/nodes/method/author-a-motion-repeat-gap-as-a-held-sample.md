# Author a motion repeat gap as a held sample

Method · `method:author-a-motion-repeat-gap-as-a-held-sample`

A deliberate beat between repetitions is visible even when both iterations have the same speed. Uniformly stretching their keyframes replaces a pause with slower motion.

- Source: docs/methods-animation-motion.md#author-a-motion-repeat-gap-as-a-held-sample
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#author-a-motion-repeat-gap-as-a-held-sample)

## Decide

Add the repeat gap after the outgoing active interval and hold its endpoint until the next start appropriate to the repeat mode.

## Expected artifact

Both gap samples match the last completed pose. Stretching the original sequence keeps moving through at least one of them.

## Check

Encode one one-second sweep with a quarter-second gap. Sample a moving frame, two points inside the gap and the next start.

## Provenance

[Pinned upstream reference](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/packages/framer-motion/src/animation/sequence/create.ts#L306) · [Upstream terms](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/LICENSE.md#L1) (MIT).
