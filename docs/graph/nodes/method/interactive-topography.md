# Contour map and raised relief from one height field

Method · `method:interactive-topography`

Generate thin elevation contours and a raised relief view from one reproducible height function, with interactive years on a route, localized hover highlights and a press-triggered particle wave.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/interactive-topography/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: contours, relief map, topography
- 'relief map' also names, in rank order: `skill:render-box-map-story-and-terrain-flythrough`

## When to use

Timeline atlases or topographic backgrounds.

## Decide

Draw both views from one cached height grid; state the real interval for measured data.

## Inputs

Height function or measured DEM, route, years.

## Method

Combine broad ridges and valleys then fine displacement; sample a grid; extract contours (marching squares) for the map; displace a mesh for relief; add hover highlight and a radial seismic wave on press.

## Expected artifact

Interactive contour and relief views.

## Check

Both views agree on landforms; labels honest about generated terrain.

## Failure clue

Contours and relief disagreeing, implied real elevations on generated land.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/interactive-topography/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:interactive-topography provenance names 'mengto skills'
