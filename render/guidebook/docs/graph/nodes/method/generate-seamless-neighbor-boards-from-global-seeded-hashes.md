# Generate seamless neighbour boards from global seeded hashes

Method · `method:generate-seamless-neighbor-boards-from-global-seeded-hashes`

Procedurally fill an endless grid of boards so that each regenerates identically and roads and rivers line up across edges, by deriving per-row and per-column features from hashes of the board coordinate.

- Source: https://github.com/jasonkneen/tiny-world-builder/blob/9b92e1b86e49275e881cea56f4eeb3d23f8877ce/.codex/skills/tinyworld-ghost-world-gen/SKILL.md
- First published 2026-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/jasonkneen/tiny-world-builder)
- Also called: chunk continuity, deterministic world gen, seeded tiles

## When to use

Chunked procedural worlds where neighbours are generated independently.

## Decide

Seed per-cell randomness with global cell coordinates, never local; make a horizontal path a function of the row only and a vertical path or river a function of the column only.

## Inputs

Board coordinates, grid size, density knobs.

## Method

Hash (boardX, boardZ, salt) for board choices; compute path Z per world row and path X and river X per column; nudge collisions; place bridges where rivers cross paths; cache results by board key.

## Expected artifact

Boards whose paths and rivers continue across edges and regenerate byte-identically.

## Check

Generate a board twice and from two neighbours: same cells; walk a path across four boards without a break.

## Failure clue

Seams at board edges or content shifting when panning back.

## Provenance

tiny-world-builder tinyworld-ghost-world-gen skill

## Links

- part of [Tiny World Builder](../repo/jasonkneen--tiny-world-builder.md) (`repo:jasonkneen/tiny-world-builder`): method:generate-seamless-neighbor-boards-from-global-seeded-hashes provenance names 'tiny world builder'
