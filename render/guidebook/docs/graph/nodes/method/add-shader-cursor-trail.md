# Add a WebGPU halftone shader cursor trail as progressive enhancement

Method · `method:add-shader-cursor-trail`

Place a full-bleed aria-hidden shader layer behind section content, with a capability gate (WebGPU, fine pointer, motion preferences, visibility, intersection) kept separate from the heavy shader bundle.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/add-shader-cursor-trail/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cursor trail, webgpu effect
- 'cursor trail' also names, in rank order: `method:emit-pointer-trail-particles-by-distance-not-time`

## When to use

A hero wants a twinkling halftone cursor trail effect.

## Decide

Load the shader only for eligible visitors; keep the static first frame and content intact.

## Inputs

Host section, framework, shader package.

## Method

Inspect framework and render mode; copy adapters; gate on capabilities; mount behind content; unmount when out of view; provide static, touch, reduced-motion and SSR fallbacks.

## Expected artifact

A gated shader trail with fallbacks.

## Check

Ineligible visitors never request the shader bundle; links stay clickable.

## Failure clue

Canvas blocking controls; GPU work while off-screen.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/add-shader-cursor-trail/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:add-shader-cursor-trail provenance names 'mengto skills'
