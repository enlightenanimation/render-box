# Camera-space raindrops that refract the live scene

Method · `method:build-lens-raindrops`

Render the scene to a sampleable target, simulate a drop field of pinned beads and runners with per-column timing, then refract the scene inside each bead in a separate pass before the HUD, with speed-responsive runoff.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-lens-raindrops/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: rain on lens, refraction pass, windshield drops

## When to use

Rain-soaked driving camera or wet lens intro.

## Decide

Refract the real scene colour; keep the HUD unrefracted.

## Inputs

Scene colour target, speed, wetness.

## Method

Render scene to target with clamp sampling; update drop field shader; refract with a second shader to another target; drive runoff by speed between min and full km/h; composite before HUD.

## Expected artifact

A lens raindrop post pass.

## Check

A strong contrast edge bends inside each bead; compare stationary and running beads side by side on a recorded frame.

## Failure clue

Beads that only blur, HUD distorted, parallel synchronized runners.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-lens-raindrops/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-lens-raindrops provenance names 'mengto skills'
