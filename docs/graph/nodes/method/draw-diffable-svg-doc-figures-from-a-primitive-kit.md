# Draw diffable SVG doc figures from a primitive kit

Method · `method:draw-diffable-svg-doc-figures-from-a-primitive-kit`

Explain UI behaviour in docs with hand-authored SVG diagrams built from reusable primitives (selection chrome, badges, pins, cursors) and shared tokens, kept in version control instead of screenshots.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/docs-svg-kit/SKILL.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: docs figure, gesture diagram, svg diagram kit

## When to use

A doc must show a gesture, alignment or before/after state a screenshot cannot.

## Decide

SVG with kit primitives and tokens; start from the template and crib finished examples.

## Inputs

Behaviour to explain, the kit.

## Method

Copy the starter; compose primitives; apply colour and type tokens; check it renders at doc width; commit beside the page.

## Expected artifact

An SVG figure embedded in a doc page.

## Check

Renders cleanly and diffs line by line on change.

## Failure clue

Raster screenshots drift from the product.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/docs-svg-kit/SKILL.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/docs-svg-kit/examples/

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:draw-diffable-svg-doc-figures-from-a-primitive-kit provenance names 'gridaco grida'
- uses [SVG](../format/svg.md) (`format:svg`): method:draw-diffable-svg-doc-figures-from-a-primitive-kit summary names 'svg'
