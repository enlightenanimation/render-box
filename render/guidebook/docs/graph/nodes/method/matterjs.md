# Set up 2D physics interactions with Matter.js

Method · `method:matterjs`

Create Engine, World, Render and Runner, add bodies and constraints, use a custom renderer or the debug renderer, and clean up fully in single-page apps.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/matterjs/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: 2d physics web, matter.js

## When to use

A page needs interactive 2D physics (falling tags, draggable bodies).

## Decide

Debug renderer for prototyping, custom rendering for production.

## Inputs

Canvas, body list, framework.

## Method

Create engine and runner; create renderer; add bodies, walls, mouse constraint; keep scroll usable; on unmount stop runner, clear world and engine, remove canvas.

## Expected artifact

A Matter.js scene.

## Check

Cleanup checklist leaves no running loops after unmount.

## Failure clue

Leaking runners; mouse constraint blocking page scroll.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/matterjs/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:matterjs provenance names 'mengto skills'
- serves [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`): docs/index/grid-toolkits.jsonl:261
- serves [render-box-playable-game-prototype](../skill/render-box-playable-game-prototype.md) (`skill:render-box-playable-game-prototype`): docs/index/grid-toolkits.jsonl:261
