# Classify PCB nets from datasheet lookups

Method · `method:classify-pcb-nets-from-datasheet-lookups`

Decide which nets are power, high-speed, impedance-controlled or differential pairs by looking up each component's datasheet pin functions, not by net-name conventions, then emit routing parameters per class.

- Source: https://github.com/drandyhaas/kicadroutingtools/tree/112cab108a7b5e3261bb0385275e80d31786b69e
- First published 2025-12-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/drandyhaas/KiCadRoutingTools)
- Also called: diff pair detection, net classification, power net widths

## When to use

Routing rules depend on net roles the names do not reveal.

## Decide

Trust pin functions from datasheets over names; record the source of each classification.

## Inputs

Board file, component part numbers, datasheets.

## Method

1) List components and pins per net. 2) Look up datasheets. 3) Classify power and ground with current-based widths. 4) Tier speeds; mark RF feeds. 5) Pair differential signals by pin function. 6) Output per-net parameters.

## Expected artifact

A net classification table with widths, impedance targets and pair settings.

## Check

Spot-check classes against datasheet pages; pairs whose names lack P/N still found.

## Failure clue

USB pair missed because nets were named D_A/D_B.

## Provenance

drandyhaas/kicadroutingtools analyze-power-nets, find-high-speed-nets, identify-diff-pairs SKILL.md

## Links

- part of [KiCadRoutingTools](../repo/drandyhaas--kicadroutingtools.md) (`repo:drandyhaas/kicadroutingtools`): method:classify-pcb-nets-from-datasheet-lookups provenance names 'drandyhaas kicadroutingtools'
