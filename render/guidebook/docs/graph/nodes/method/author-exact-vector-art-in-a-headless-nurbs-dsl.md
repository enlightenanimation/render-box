# Author exact vector art in a headless NURBS DSL

Method · `method:author-exact-vector-art-in-a-headless-nurbs-dsl`

Write illustrations and CAD profiles as text in a headless 2D engine with NURBS, conics, fillets and booleans, and export exact SVG/AI/PDF in milliseconds.

- Source: https://github.com/wrong-nebula/clipen/blob/40f87ccff9ef8aff876508a1e21058fee33b195f/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/wrong-nebula/clipen)
- Also called: clipen, headless illustrator, nurbs 2d, vector dsl
- 'clipen' also names, in rank order: `repo:wrong-nebula/clipen`

## When to use

Precise vector artwork or a 2D profile must be written by code.

## Decide

Use booleans and fillets on exact curves instead of polygon approximations.

## Inputs

Design intent, artboards.

## Method

Write .clipen source; build; export SVG/AI/PDF; audit geometry.

## Expected artifact

Vector files with exact curves.

## Check

Audit reports closed paths and no self-intersections.

## Failure clue

Flattened curves from early polygon conversion.

## Provenance

github.com/wrong-nebula/clipen SKILL.md

## Links

- implements [SVG](../format/svg.md) (`format:svg`): method:author-exact-vector-art-in-a-headless-nurbs-dsl summary names 'svg'
- part of [Clipen](../repo/wrong-nebula--clipen.md) (`repo:wrong-nebula/clipen`): method:author-exact-vector-art-in-a-headless-nurbs-dsl method names 'clipen'
