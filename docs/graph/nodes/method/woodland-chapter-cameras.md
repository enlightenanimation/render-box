# Scroll-chapter cameras over one seeded valley

Method · `method:woodland-chapter-cameras`

One seeded terrain with a creek centreline sampled for roots, stones and camera rails; per-chapter eye, target and lens poses for hero, story and footer, with layered fog revealing a distant ridge.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/woodland-chapter-cameras/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: fog layers, scroll camera chapters, valley scene

## When to use

A live scroll page staging one 3D landscape across sections.

## Decide

Use one world and renderer with distinct authored poses, not separate scenes per section.

## Inputs

Height field, creek path, chapter list.

## Method

Build terrain around a creek; place trees by height field with near hero silhouettes and far instanced groups; keep an unplanted gap for fog; author eye/target/lens per chapter; interpolate on scroll.

## Expected artifact

A scroll-driven landscape page.

## Check

Each chapter pose frames its intended view; objects sit on the terrain.

## Failure clue

Floating trees, chapters needing scene rebuilds.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/woodland-chapter-cameras/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:woodland-chapter-cameras provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/woodland-chapter-cameras/demo/index.html names 'three'
