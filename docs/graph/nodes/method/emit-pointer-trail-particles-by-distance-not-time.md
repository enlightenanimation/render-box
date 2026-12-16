# Emit pointer-trail particles by distance, not time

Method · `method:emit-pointer-trail-particles-by-distance-not-time`

Keep a cursor trail continuous at any hand speed by accumulating distance moved and spawning a mote per fixed step along the segment, with a small idle emission and coasting so the trail neither breaks into dots nor piles up.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/pointer-trail-emitter/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: comet tail, cursor trail, mouse particles, spark trail
- 'cursor trail' also names, in rank order: `method:add-shader-cursor-trail`

## When to use

A particle trail follows a pointer and must stay legible from a crawl to a flick.

## Decide

Spend accumulated distance in fixed steps with a per-frame cap; place each mote at its owed position on the segment.

## Inputs

Pointer positions per frame, step length, particle buffer.

## Method

Add the frame's movement to an accumulator and spawn while it exceeds the step, interpolating position along the segment. Take the ring-buffer slot before advancing it. Lag the emitter slightly behind the pointer; emit a sparse breath while idle; let the emitter coast to a stop. Anchor the trail to screen space in 3D scenes. Provide touch and reduced-motion fallbacks.

## Expected artifact

A trail with constant spacing along the path.

## Check

Draw the same fixed path fast and slow and compare spacing; toggle a timer emitter to see the failure.

## Failure clue

Gaps on fast flicks, clumps on a resting cursor, ordering glitches from ring-buffer reuse.

## Provenance

mengto/skills agent-skills/web-design/pointer-trail-emitter/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:emit-pointer-trail-particles-by-distance-not-time provenance names 'mengto skills'
