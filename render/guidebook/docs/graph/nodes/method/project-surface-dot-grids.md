# Project perspective-correct dot grids onto surfaces

Method · `method:project-surface-dot-grids`

Define a dotted scan grid in the owning surface's UVs or physical coordinates so it stays attached through camera motion, and gate its opacity to the story cue.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/project-surface-dot-grids/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: ar dot grid, surface scan pattern

## When to use

An AR reveal of dots on windows, walls or floors must stay attached during camera moves.

## Decide

Choose the surface that owns the pattern; never draw it in screen space.

## Inputs

Surface geometry or tracked plane, cue timing.

## Method

Pick owning surface; build grid in its coordinates; handle occlusion; fade over the cue window (for example the last twelve of 48 frames); compare first, fastest and last frames.

## Expected artifact

A surface-locked dot grid pass.

## Check

Dots do not swim relative to the surface on the fastest frame.

## Failure clue

Grid sliding across surfaces; drawn in screen space.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/project-surface-dot-grids/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:project-surface-dot-grids provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/procedural-film/project-surface-dot-grids/SKILL.md names 'three'
