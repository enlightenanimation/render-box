# Design crease patterns by differentiable folding

Method · `method:design-crease-patterns-by-differentiable-folding`

Make fold kinematics differentiable and optimise crease geometry so the folded sheet matches a target cross-section, height field, surface or image.

- Source: https://github.com/zhubryan/foldforge/blob/31c6d4e1dffa4aee5d466a26511f36dab0025eb2/notebooks/M2-M5_design_pipeline.ipynb
- First published 2026-07-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/ZhuBryan/FoldForge)
- Also called: differentiable simulation, inverse origami, origamizer
- 'differentiable simulation' also names, in rank order: `tool:nvidia-warp`

## When to use

A target 3D shape should be reached by folding one sheet.

## Decide

Optimise pleat parameters by gradient rather than search.

## Inputs

Target shape, sheet size.

## Method

Parametrise pleats; compute folded geometry differentiably; loss to target; gradient steps; check foldability and collisions; export pattern and STL.

## Expected artifact

Crease pattern SVG and folded STL.

## Check

Folded result within tolerance of target; foldability tests pass.

## Failure clue

Self-collision ignored by the loss.

## Provenance

github.com/zhubryan/foldforge notebooks M2-M5 and M7

## Links

- part of [FoldForge](../repo/zhubryan--foldforge.md) (`repo:zhubryan/foldforge`): method:design-crease-patterns-by-differentiable-folding expected_artifact names 'crease pattern'
