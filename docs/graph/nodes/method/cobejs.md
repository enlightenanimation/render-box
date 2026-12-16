# Add a lightweight interactive globe with cobe

Method · `method:cobejs`

Use the small cobe canvas globe library for a spinning globe with markers and drag rotation instead of full three.js.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/cobejs/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cobe globe

## When to use

A hero or about page wants a small decorative interactive globe.

## Decide

Prefer cobe over three.js when only a globe is needed.

## Inputs

Canvas, marker list, React or plain JS.

## Method

Set up canvas with device pixel ratio; configure globe; add markers; add drag rotation; pause off-screen; clean up on unmount.

## Expected artifact

A canvas globe.

## Check

Sharp at high DPI; destroyed on unmount.

## Failure clue

Memory leak from not destroying; blurry canvas.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/cobejs/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:cobejs provenance names 'mengto skills'
