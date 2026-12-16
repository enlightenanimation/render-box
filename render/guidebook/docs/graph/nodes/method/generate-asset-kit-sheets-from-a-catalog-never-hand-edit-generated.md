# Generate asset kit sheets from a catalog; never hand-edit generated sheets

Method · `method:generate-asset-kit-sheets-from-a-catalog-never-hand-edit-generated`

Describe a set of related pieces (scenery, gear, effects, item icons) as a catalog with ids, options and sizes, draw pieces in family files, and let a generator write one sheet per entry.

- Source: https://github.com/leduardo99/diorama/blob/37324f92d0916ef6d5cf9ad272a89182a7b8a3f1/.agents/skills/diorama-kits/SKILL.md
- First published 2026-10-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/leduardo99/diorama)
- Also called: asset kit, catalog-driven sprites, gear kit, generated sheets, scenery kit
- 'asset kit' also names, in rank order: `method:build-named-voxel-scenes-and-export-glb-and-vox`

## When to use

A game needs many related pieces that scenes, outfits and editors share.

## Decide

Change the catalog and regenerate; a generated sheet is never edited; a one-off prop is not a kit.

## Inputs

Theme with camera and volumes, space profile, list of pieces.

## Method

Start the kit with its scaffold (catalog, index, first piece) so checks pass at once; add each piece in its family file and catalog entry in the same change; run the generator (force only to rewrite generated sheets); export; check joins, scale and fit; build scenes and outfits from kit pieces.

## Expected artifact

catalog.ts, family files, generated sheets and exports.

## Check

Strict check clean; scale warnings absent; walls and floors join.

## Failure clue

Edits lost when a generated sheet is regenerated; force used on a kit holding real pieces.

## Provenance

leduardo99/diorama .agents/skills/diorama-kits/SKILL.md

## Links

- part of [diorama](../repo/leduardo99--diorama.md) (`repo:leduardo99/diorama`): method:generate-asset-kit-sheets-from-a-catalog-never-hand-edit-generated provenance names 'leduardo99 diorama'
