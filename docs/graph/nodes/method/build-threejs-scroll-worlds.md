# Build a scroll-conducted persistent three.js world

Method · `method:build-threejs-scroll-worlds`

Build one detailed real-time world whose camera, light, fog, materials and DOM story evolve across authored chapters with native scroll as the deterministic conductor, keeping renderer and scene alive.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/build-threejs-scroll-worlds/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: 3d scrollytelling, scroll world
- 'scroll world' also names, in rank order: `repo:oso95/scroll-world`, `method:build-a-scroll-scrubbed-fly-through-from-dive-and-connector-clips`

## When to use

3D scrollytelling where objects must stay spatial and interactive across compositions.

## Decide

One persistent world, not videos disguised as 3D; native scroll as the single conductor.

## Inputs

Chapter plan, scene ledger, budgets, assets.

## Method

Write chapter and scene ledgers; build the world once; map scroll progress to camera, light and fog keys; sync DOM story; budget draw calls and textures; run quality and QA references before optimising.

## Expected artifact

A scroll-driven WebGL world.

## Check

Deterministic state at any scroll position (reload, jump, reverse); performance budget met.

## Failure clue

Scene rebuilt per chapter; scroll-jacking; video pretending to be 3D.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/build-threejs-scroll-worlds/SKILL.md

## Links

- cites [scroll-world](../repo/oso95--scroll-world.md) (`repo:oso95/scroll-world`): repo:oso95/scroll-world locator names 'scroll world'
- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-threejs-scroll-worlds provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/web-design/build-threejs-scroll-worlds/demo/index.html names 'three'
