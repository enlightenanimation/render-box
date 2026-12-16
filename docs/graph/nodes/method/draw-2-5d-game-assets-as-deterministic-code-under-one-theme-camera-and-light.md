# Draw 2.5D game assets as deterministic code under one theme, camera and light

Method · `method:draw-2-5d-game-assets-as-deterministic-code-under-one-theme-camera-and-light`

Write props, scenery, effects, icons and HUD pieces as TypeScript drawings that share one theme (palette, camera, light, materials) and export them as PNG sheets with atlas JSON, with source, sheet and export mirrored path for path.

- Source: https://github.com/leduardo99/diorama/blob/37324f92d0916ef6d5cf9ad272a89182a7b8a3f1/AGENTS.md
- First published 2026-10-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/leduardo99/diorama)
- Also called: 2.5d assets as code, atlas json export, code-drawn game art, sprite sheet from code
- '2 5d assets as code' also names, in rank order: `repo:leduardo99/diorama`

## When to use

A 2.5D top-down game needs a consistent family of sprites that an agent can edit and re-export.

## Decide

Everything visual comes from the theme; no randomness or clock in drawings; a thin sheet file per export; generated sheets are never hand-edited.

## Inputs

Project theme (palette ramps, camera, light, outline), space profile (grid, character scale), asset brief.

## Method

Draw the asset in src/ using theme colours only; add a one-line sheet that re-exports it; export to assets/ at the mirrored path; run the project check (types, layout rules, determinism) and strict mode after export so every sheet has its export and none is orphaned; review with the inspect ladder.

## Expected artifact

PNG sheet plus atlas JSON per asset, re-exportable byte for byte.

## Check

Strict check clean; same source exports identical pixels; inspect numbers within the quality bar.

## Failure clue

Raw colours or Math.random in drawings, a sheet without its export, assets created in the examples folder.

## Provenance

leduardo99/diorama .agents/skills/{diorama,diorama-volume}/SKILL.md, AGENTS.md, docs/guides/volume

## Links

- part of [diorama](../repo/leduardo99--diorama.md) (`repo:leduardo99/diorama`): method:draw-2-5d-game-assets-as-deterministic-code-under-one-theme-camera-and-light provenance names 'leduardo99 diorama'
- uses [JSON](../format/json.md) (`format:json`): method:draw-2-5d-game-assets-as-deterministic-code-under-one-theme-camera-and-light summary names 'json'
- uses [PNG](../format/png.md) (`format:png`): method:draw-2-5d-game-assets-as-deterministic-code-under-one-theme-camera-and-light summary names 'png'

## Linked from

- [Prove a look on one prop and one character before producing in bulk](prove-a-2-5d-look-on-one-prop-and-one-character-before-bulk.md) (`method:prove-a-2-5d-look-on-one-prop-and-one-character-before-bulk`) uses this
- [Sprite sheet inspect and contact-sheet ladder](../verifier/sprite-sheet-inspect-and-contact-sheet-ladder.md) (`verifier:sprite-sheet-inspect-and-contact-sheet-ladder`) verifies this
