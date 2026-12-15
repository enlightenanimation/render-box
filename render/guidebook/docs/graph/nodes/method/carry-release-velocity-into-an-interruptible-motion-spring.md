# Carry release velocity into an interruptible motion spring

Method · `method:carry-release-velocity-into-an-interruptible-motion-spring`

A drawer released toward its destination should continue in that direction while a counter-motion release should visibly slow or reverse. Equal release coordinates do not imply equal initial conditions.

- Source: docs/methods-animation-motion.md#carry-release-velocity-into-an-interruptible-motion-spring
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#carry-release-velocity-into-an-interruptible-motion-spring)

## Decide

Transfer the gesture velocity into a spring that settles by displacement and speed. Use a fixed-end easing when the cut must land on a scheduled frame.

## Expected artifact

The initial slopes retain the velocity signs and all trials settle at the target. The zero-velocity rival starts flat at every release.

## Check

Release from the same coordinate with positive, zero and negative velocities. Sample the first two post-release frames and the eventual resting position.

## Provenance

[Pinned upstream reference](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/packages/motion-dom/src/animation/generators/spring.ts#L307) · [Upstream terms](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/LICENSE.md#L1) (MIT).
