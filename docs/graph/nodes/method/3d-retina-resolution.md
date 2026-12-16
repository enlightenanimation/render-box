# Render WebGL sharply at 200 percent and on HiDPI displays

Method · `method:3d-retina-resolution`

Treat 200% as two drawing-buffer pixels per CSS pixel, choose fixed, auto-capped or native scale deliberately, resize renderer and post targets together, map pointer coordinates correctly and fall back by measurement.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-retina-resolution/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: 2x render, HiDPI, devicePixelRatio, retina

## When to use

Blurry WebGL output or an explicit 2x / 200% render request.

## Decide

Fixed 2 when 200% is asked; min(dpr,2) labelled Auto otherwise.

## Inputs

Canvas CSS size, device pixel ratio, post-processing chain.

## Method

Set pixel ratio per chosen mode; resize every render target and composer with the drawing buffer; convert pointer coordinates in CSS space; measure frame time at 1x and 2x with the same camera; check GPU limits before allocating; step down quality when budgets fail.

## Expected artifact

A canvas rendering at the intended density with synced targets.

## Check

Compare 1x and 2x captures at same apparent size: thin edges sharper, picking and UI aligned, target sizes logged.

## Failure clue

Post targets left at 1x, pointer picks offset, claiming 200% on a 1x auto display.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-retina-resolution/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-retina-resolution provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-retina-resolution/SKILL.md names 'three'
