# Build a reference atlas from ID-labelled contact-sheet prompts

Method · `method:build-a-reference-atlas-from-id-labelled-contact-sheet-prompts`

Generate many catalogue entries per image call by prompting a fixed grid where each cell carries a printed entry id and one distinct feature, then slice the cells and review content separately from geometry.

- Source: https://github.com/GladosAI/female-appearance-atlas/blob/d04179c1ec2b86b834324ed930d7eee99e92dd59/tools/prepare_image_jobs.py
- First published 2026-11-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/GladosAI/female-appearance-atlas)
- Also called: catalogue sheet, character design atlas, contact sheet prompt, reference atlas

## When to use

Building a large visual reference catalogue (hairstyles, costumes, scenes, materials) with a text-to-image model.

## Decide

Batch entries into one sheet per category and fixed grid; keep a permanent id registry so renames never change identity.

## Inputs

Entry list with ids and names, grid size, shared style block, image model.

## Method

Write one prompt template: use case, asset type, exact rows and columns, reading order, blank trailing cells, id printed top-left of each cell, no other text, shared style and framing rules. Fill only the entry list per sheet. Save prompt, sheet and entries as a job record. Slice cells by grid; check geometry automatically and confirm by eye that each cell shows its named feature.

## Expected artifact

Sliced, id-tagged reference images with their recorded prompt.

## Check

Grid slice passes bounds checks; a human confirms each cell matches its id.

## Failure clue

Cells drawn out of order, wrong count, text labels misspelled, or geometry passes while the picture shows the wrong feature.

## Provenance

GladosAI/female-appearance-atlas prompts/image-prompts-v*.json, source/scene-prompts-v7*.json, AGENTS.md

## Links

- part of [female-appearance-atlas](../repo/gladosai--female-appearance-atlas.md) (`repo:gladosai/female-appearance-atlas`): method:build-a-reference-atlas-from-id-labelled-contact-sheet-prompts provenance names 'gladosai female appearance atlas'
