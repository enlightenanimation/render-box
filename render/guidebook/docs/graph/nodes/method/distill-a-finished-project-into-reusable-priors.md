# Distill a finished project into reusable priors

Method · `method:distill-a-finished-project-into-reusable-priors`

After a project ships, audit it, then lift what worked into framework priors: genre skeletons, shared modules, contracts and an art pack keyed by raw generation call with its prompt and layout.

- Source: https://github.com/tettethu/vibegame/blob/bbfbe80789c2dc777ce3c397138ebfa39c1273e8/src/skills/self-evolve/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/tettethu/VibeGame)
- Also called: project to template, self-evolve, skill distillation

## When to use

A finished generated project should make the next one in the same genre start ahead.

## Decide

Promote only audited, data-driven code; key art recipes by the raw image prompt, not by final cut assets.

## Inputs

Finished project; asset manifest; image generation log; GDD; runtime code.

## Method

1. Self-check: engine-expressible facts (scale, offsets, colliders, timing) live in scene/config data; no unexplained numbers in scripts; single-node config stays inline. Fix before continuing. 2. Find assets actually loaded at runtime. 3. Trace each to its raw generation call and recover prompt, layout and hints into an art pack. 4. Promote code into a skeleton, modules and contracts.

## Expected artifact

Skeleton folder, art-pack.md and updated contracts that the next init ships.

## Check

Start a new project from the skeleton and confirm it runs and regenerates comparable assets from the art pack.

## Failure clue

Skeleton depends on hard-coded script values; art pack lists post-processed assets without their source prompt.

## Provenance

tettethu/VibeGame src/skills/self-evolve and artist-self-evolve

## Links

- part of [VibeGame](../repo/tettethu--vibegame.md) (`repo:tettethu/vibegame`): method:distill-a-finished-project-into-reusable-priors provenance names 'tettethu vibegame'
