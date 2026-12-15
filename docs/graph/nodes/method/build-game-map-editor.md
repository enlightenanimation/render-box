# Production-linked browser map editor with an explicit authority boundary

Method · `method:build-game-map-editor`

A paused director view derived from authored placements into a versioned editor document, with outliner, selection, snapping, inspector, AI overlays, local drafts with undo and export, a protected route, and no mutation of live data.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-map-editor/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: director view, level editor, map editor

## When to use

Designers need to inspect and draft game placements in the browser.

## Decide

Drafts stay local and exported; production data is never written by the editor.

## Inputs

Authoritative world, zone, spawn and enemy definitions.

## Method

Locate authoritative data and world builder; derive an editor document; add editing tools and overlays (aggro, leash, patrol); support import, export, undo, reset; gate the route; label fallbacks.

## Expected artifact

An editor route and export format.

## Check

Validate exported drafts; confirm the live world is unchanged after edits.

## Failure clue

Editor writing production placements, fallbacks unlabelled.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-map-editor/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-map-editor provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-game-map-editor/SKILL.md names 'three'
