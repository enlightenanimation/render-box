# Gate game design documents with genre-weighted section and data contracts

Method · `method:gate-game-design-documents-with-genre-weighted-section-and-data-contracts`

Each genre adds a contract file listing required design-document sections with minimum weights and typed data tables (fields, min rows, unique ids, references, branch graphs) that a lint checks before building.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/skills/ga-production/workflows/_base.json
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: design doc lint, game design template, genre contract, prd gate, spec check

## When to use

An agent writes design documents for a game and you need a mechanical check that they are complete for that genre.

## Decide

Inherit a base contract and add only the genre's sections and data tables; fail on missing sections, short tables, duplicate ids or dangling references.

## Inputs

Base contract, genre contract, design folder.

## Method

Base lists the shared documents (concept, PRD, design, narrative, systems, art, audio, flow) and section weights. A genre file adds documents (for example action feel probes) and data tables with typed fields such as positive milliseconds, id lists and enumerations. Run the spec lint on the frozen contract before applying a template and again at each milestone.

## Expected artifact

Design folder that passes the genre contract.

## Check

The lint run reports zero missing sections and valid tables; references resolve; branch graphs reach an ending.

## Failure clue

Sections present but empty; ids reused across tables; a branch graph with an unreachable node.

## Provenance

HKUDS/Game-Anything harness/skills/ga-production/workflows/*.json, ga-production/SKILL.md

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:gate-game-design-documents-with-genre-weighted-section-and-data-contracts provenance names 'hkuds game anything'
- uses [JSON](../format/json.md) (`format:json`): method:gate-game-design-documents-with-genre-weighted-section-and-data-contracts provenance names 'json'

## Linked from

- [Advance a game through owner checkpoints: style, greybox, slice, feedback](advance-a-game-through-owner-checkpoints-style-greybox-slice-feedback.md) (`method:advance-a-game-through-owner-checkpoints-style-greybox-slice-feedback`) uses this
