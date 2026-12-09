# Render a dark ordered-dither procedural background

Method · `method:dither-background`

A near-black background of enlarged square pixels with visible Bayer ordered dithering over slow organic waves or cloud masses, with one main bright mass.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/dither-background/SKILL.md
- Also called: bayer dither

## When to use

A dark interface needs an atmospheric monochrome dither field.

## Decide

One main bright mass; slow drift; no flicker.

## Inputs

Canvas or shader, noise field, Bayer matrix.

## Method

Compute low-resolution noise; quantise with a Bayer threshold matrix; upscale with nearest filtering; drift slowly.

## Expected artifact

A dither background layer.

## Check

No flicker at rest; brightness concentrated in one mass.

## Failure clue

Uniform full-screen brightness; shimmering pixels.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/dither-background/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:dither-background provenance names 'mengto skills'
