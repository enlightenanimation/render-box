# Derive walkable regions from a generated map by overlay and review

Method · `method:derive-walkable-regions-from-a-generated-map-by-overlay-and-review`

Turn a generated top-down game map into gameplay data in stages: map from a plan, region and element overlays, walkable ground painted in a key colour, each stage reviewed by a vision model with a fallback.

- Source: https://github.com/tensor2023/openpixel-rpg/blob/12e6feddcea5b4b2283826ec135ec07e6ee7ea50/GeoPixel/generators/map/src/index.mjs
- First published 2026-05-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/tensor2023/OpenPixel-RPG)
- Also called: VLM review, game map pipeline, map overlay, walkable mask

## When to use

A generated RPG map must become collision and region data.

## Decide

Keep the art style prompt highest priority; near-overhead view only.

## Inputs

User idea, art style, map plan, region and element lists.

## Method

Generate the map with hard constraints; review it against a checklist; confirm and overlay regions, then elements; generate a cyan walkable overlay on the same map; review original and overlay side by side; use the fallback prompt when review fails; extract masks from the key colour.

## Expected artifact

Map image plus region, element and walkable masks.

## Check

Reviewer passes each stage; mask pixels align with paths and floors.

## Failure clue

Perspective or isometric maps; furniture marked walkable.

## Provenance

tensor2023/openpixel-rpg GeoPixel/generators/map/prompts/*.md

## Links

- part of [OpenPixel-RPG](../repo/tensor2023--openpixel-rpg.md) (`repo:tensor2023/openpixel-rpg`): method:derive-walkable-regions-from-a-generated-map-by-overlay-and-review provenance names 'tensor2023 openpixel rpg'
