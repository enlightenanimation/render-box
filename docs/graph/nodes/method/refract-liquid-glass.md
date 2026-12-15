# Refract a live backdrop through a liquid-glass panel

Method · `method:refract-liquid-glass`

Build draggable glass panels that bend the scene behind them through a rounded lip, with responsive rim reflections and elastic motion, tested against a thin straight test target.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/refract-liquid-glass/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: liquid glass, liquid glass React components, refraction panel, 液态玻璃折射效果
- 'liquid glass' also names, in rank order: `style:glass-and-liquid-gloss`

## When to use

A UI needs scene-aware glass refraction, not a blur.

## Decide

Start from a visual test target (thin diagonal, bright frame, dark surface) and tune until the line stays recognisable.

## Inputs

Backdrop render target, panel shape, device scale.

## Method

Render backdrop; displace samples by lip profile; add rim reflections; size buffer to CSS rect times device scale; drag and release with spring motion.

## Expected artifact

A WebGL glass panel over a live scene.

## Check

Drag across the test target at 1x and 2x: line curves inside the shoulder and meets the undisturbed scene outside.

## Failure clue

Blurry text from wrong buffer size; seams at the panel edge.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/refract-liquid-glass/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:refract-liquid-glass provenance names 'mengto skills'
