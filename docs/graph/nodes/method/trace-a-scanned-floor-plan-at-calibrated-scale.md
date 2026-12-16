# Trace a scanned floor plan at calibrated scale

Method · `method:trace-a-scanned-floor-plan-at-calibrated-scale`

Put a plan image under the editor, calibrate scale from two points with a known printed dimension (X and Y separately if stretched), detect walls, trace them, overlay to compare, then check room areas against printed areas.

- Source: https://github.com/leandrodaf/3d-new-era-ai/blob/60f4531587d1b3f34b767915d3d4489cf4452103/crates/newera-mcp/src/prompts/trace-a-floor-plan.md
- First published 2026-09-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/3dneweraai/3d-new-era-ai)
- Also called: floor plan tracing, plan to walls, scan calibration

## When to use

A user has a photo, scan or PDF of an existing floor plan.

## Decide

Use a printed dimension as the calibration reference; two or more calibrations when the scan is stretched.

## Inputs

Plan image; two pixel points and their real distance.

## Method

Set background with calibration; list detected walls without drawing; narrow by region or threshold if furniture is picked up; trace in one undo step; render overlay at half opacity; fix off-line walls; create rooms by clicking inside; compare areas.

## Expected artifact

Walls and rooms at real scale.

## Check

Overlay shows walls on the scan lines; computed room areas match printed ones.

## Failure clue

Areas off by a constant factor (bad calibration); furniture traced as walls.

## Provenance

leandrodaf/3d-new-era-ai crates/newera-mcp/src/prompts/trace-a-floor-plan.md

## Links

- part of [3d-new-era-ai](../repo/leandrodaf--3d-new-era-ai.md) (`repo:leandrodaf/3d-new-era-ai`): method:trace-a-scanned-floor-plan-at-calibrated-scale provenance names 'leandrodaf 3d new era ai'
