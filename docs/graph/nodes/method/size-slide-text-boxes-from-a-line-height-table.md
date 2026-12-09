# Size slide text boxes from a line-height table on a fixed canvas

Method · `method:size-slide-text-boxes-from-a-line-height-table`

Edit generated slides by numbers: a fixed 1000x562.5 canvas with 50px margins, text box heights looked up from a font-size by line-count table, a type scale per role, and explicit left/top per element computed from neighbours.

- Source: https://github.com/thu-maic/openmaic
- Also called: slide dsl, slide layout, text overflow, type scale

## When to use

An agent patches or replaces text on slide elements one at a time.

## Decide

When new words overflow: shorten words first, then step to the next table row, then widen the box. Take size from siblings sharing the role on that page.

## Inputs

Element geometry, font size, new content, neighbours' boxes.

## Method

Compute characters per line as (width-20)/font size and keep the longest line at most 75% of it; count lines per paragraph plus wraps, add about 0.8 line of slack, round up; look up height at the largest font present; recompute centred left after width changes; align to the column neighbours already use.

## Expected artifact

Patched elements whose boxes contain their text and sit on the page's grid.

## Check

Rendered page shows no spill past boxes and no element a few pixels off a shared edge.

## Failure clue

Keeping the old height after replacing words; averaging font sizes; asking the page to align itself.

## Provenance

thu-maic/openmaic skills/agent-runtime/slide-craft/SKILL.md, slide-dsl/SKILL.md, lib/prompts/snippets/element-types.md

## Links

- alternative to [Hand-write SVG slides, then convert to native PPTX](hand-write-svg-slides-then-convert-to-native-pptx.md) (`method:hand-write-svg-slides-then-convert-to-native-pptx`): OpenMAIC edits a JSON slide DSL by table-driven geometry instead of SVG
- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`)
