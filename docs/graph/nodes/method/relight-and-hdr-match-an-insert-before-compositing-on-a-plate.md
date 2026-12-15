# Relight and HDR-match an insert before compositing on a plate

Method · `method:relight-and-hdr-match-an-insert-before-compositing-on-a-plate`

Before compositing generated or edited elements onto a plate, transfer the plate's lighting, match HDR range, fit to plate size, then composite by mask and write deliverables.

- Source: https://github.com/ainvfx/ainvfx-paintaplate/blob/63eb2b2484a2412bdbcb10656e3b52c2fe7ef500/web/workflows/export.json
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/AInVFX/ainvfx-paintaplate)
- Also called: HDR match comp, relight transfer

## When to use

An element made elsewhere looks pasted on a plate.

## Decide

Match light and range first; composite last.

## Inputs

Plate, insert layers, masks.

## Method

Convert colour spaces; relight transfer; HDR match; fit to plate; composite frames by mask; save frames and movie.

## Expected artifact

Composited plate frames and movie.

## Check

Compare insert and plate luminance histograms; check edges at mask.

## Failure clue

Insert brighter than plate range; mask halo.

## Provenance

ainvfx/ainvfx-paintaplate web/workflows/comp.json, export.json, hdr.json, hdr_comp.json

## Links

- part of [ainvfx-paintaplate](../repo/ainvfx--ainvfx-paintaplate.md) (`repo:ainvfx/ainvfx-paintaplate`): method:relight-and-hdr-match-an-insert-before-compositing-on-a-plate provenance names 'ainvfx ainvfx paintaplate'
