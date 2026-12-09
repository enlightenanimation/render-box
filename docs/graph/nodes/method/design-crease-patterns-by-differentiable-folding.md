# Design crease patterns by differentiable folding

Method · `method:design-crease-patterns-by-differentiable-folding`

Make fold kinematics differentiable and optimise crease geometry so the folded sheet matches a target cross-section, height field, surface or image.

- Also called: differentiable simulation, inverse origami, origamizer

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

- part of [FoldForge](../repo/zhubryan--foldforge.md) (`repo:zhubryan/foldforge`)
