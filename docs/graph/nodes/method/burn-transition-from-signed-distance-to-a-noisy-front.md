# Burn transition from signed distance to a noisy front

Method · `method:burn-transition-from-signed-distance-to-a-noisy-front`

Change scenes with a paper-burn wipe: one full-screen pass classifies each pixel as frozen old frame, burning band or live new scene from its signed distance to a noise-displaced front, adding char and ember glow.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/paper-cinder-transition/PROMPT.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cinder wipe, ember dissolve, page burn, paper burn transition

## When to use

A fade or slide between pages or chapters looks cheap and a fire wipe is wanted.

## Decide

Freeze the outgoing frame, keep the incoming scene live behind the front, and compute the front distance in CSS pixels for a crisp edge.

## Inputs

Captured old frame, live new scene, baked noise texture, sweep direction and duration.

## Method

Compute signed distance to the noisy front per pixel. Reveal the new scene behind it with a pixel-wide antialias. Overlay a narrow band of porous charcoal masked by alpha and add an ember gradient and thin bright thread ahead of it. Bake noise and slopes once. Pause when hidden and give reduced-motion users a plain cut.

## Expected artifact

A one-pass composite transition.

## Check

Scrub the transition and check the edge stays sharp and the old frame never moves under the flame.

## Failure clue

A soft blotchy edge, the old page animating behind the flame, or the reveal showing a still image.

## Provenance

mengto/skills agent-skills/web-design/paper-cinder-transition/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:burn-transition-from-signed-distance-to-a-noisy-front provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/web-design/paper-cinder-transition/SKILL.md names 'three'
