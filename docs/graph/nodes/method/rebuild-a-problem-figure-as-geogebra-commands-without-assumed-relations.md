# Rebuild a problem figure as GeoGebra commands without assumed relations

Method · `method:rebuild-a-problem-figure-as-geogebra-commands-without-assumed-relations`

From a math problem text and its figure, classify every point as given-coordinate, text-defined derived, or free (estimated from the picture against anchor points), then emit an ordered GeoGebra command list.

- Also called: anti-assumption rule, figure to geogebra, geogebra reconstruction, geometry diagram rebuild

## When to use

A geometry or function problem image must become an exact, editable construction.

## Decide

Use Midpoint/Intersect only when the text defines the relation; a point that merely looks like a midpoint is a free point with estimated coordinates; the figure is authoritative only when the text refers to it.

## Inputs

Problem text, figure image.

## Method

Detect figure-reference words; list constraints and relations; place given points, then derived points by command, then free points by proportional estimate (image y flips), then segments and shapes, then hidden helpers, then styles; use bracket syntax, integer-coefficient conics, lg for log10, no comments.

## Expected artifact

JSON with constraints, relations and an ordered GeoGebra command list.

## Check

Commands pass a GeoGebra syntax validator; every visible figure element exists.

## Failure clue

Parenthesis calls like Circle(A,3), fractional conic equations, invented midpoints.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/agents/vision_solver/prompts/geogebra.md; tests/visualizers/test_ggb_validator.py

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`)
- requires [GeoGebra](../tool/geogebra.md) (`tool:geogebra`)
