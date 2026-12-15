# Build a 2D game map as generated art plus validated layout data

Method · `method:build-a-2d-game-map-as-painted-art-plus-validated-layout-data`

Map art (tiles, plates, parallax) comes from image generation; layout, collision, exits and spawns are written as data, checked for reachability, previewed as a playable page and exported to Tiled, Godot or LDtk.

- Source: https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/generate2dmap/SKILL.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/0x0funky/agent-sprite-forge)
- Also called: 2d map generation, ldtk tiled export, tilemap with collision

## When to use

A playable level, tilemap or scene plate is requested.

## Decide

A background picture needs no game data; a playable map needs explicit geometry beyond a painting.

## Inputs

Camera and art conventions, room list, exits.

## Method

1) Generate art layers. 2) Write layout and collision data. 3) Run collision, navigation and reachability checks. 4) Build an HTML preview. 5) Export to the target editor format.

## Expected artifact

Art layers, map JSON, preview page, editor export.

## Check

Every exit and spawn reachable; export re-renders to the same layout.

## Failure clue

Collision painted into art but missing from data; unreachable exits.

## Provenance

https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/generate2dmap/SKILL.md

## Links

- part of [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): method:build-a-2d-game-map-as-painted-art-plus-validated-layout-data provenance names '0x0funky agent sprite forge'
- uses [godot](../tool/godot.md) (`tool:godot`): method:build-a-2d-game-map-as-painted-art-plus-validated-layout-data summary names 'godot'
