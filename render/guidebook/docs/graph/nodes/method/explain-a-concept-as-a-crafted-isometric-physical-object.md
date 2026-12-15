# Explain a concept as a crafted isometric physical object

Method · `method:explain-a-concept-as-a-crafted-isometric-physical-object`

Instead of boxes and arrows, invent a real machine whose working is the concept and draw it as a detailed isometric SVG with shaded solids, correct painter's order, a live readout driven by the same model, and calm motion.

- Source: https://github.com/wheresryan22/anatomy/blob/1482e8469b0a9e0d8cc18ea2740a01423d29ae80/SKILL.md
- First published 2026-10-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/wheresryan22/anatomy)
- Also called: explainer figure, isometric illustration, technical drawing SVG
- 'explainer figure' also names, in rank order: `method:build-a-verified-visual-explainer-with-two-engines`
- 'isometric illustration' also names, in rank order: `style:isometric-and-miniature`, `method:write-only-the-figure-against-a-fixed-scene-kernel-with-a-size-budget`, `style:isometric-and-miniature/isometric-tech-illustration`

## When to use

A blog, doc or landing page needs an explanatory figure of an algorithm or system.

## Decide

Map the idea to a recognisable physical mechanism; numbers shown come from the model that moves the parts.

## Inputs

Concept and its numbers, theme, target (HTML or React), closest shipped example.

## Method

Choose the object mapping; start from the nearest example; build parts as solids with four-tone shading; sort by depth; add a framed card with title, hint and readout; animate with eased motion; optionally layer WebGL effects registered to the isometric planes; run the geometry audit; take close-ups of every joint and look at them.

## Expected artifact

Standalone HTML (or TSX) figure, optional A4 PDF.

## Check

Audit reports no interpenetration, every part on a mount, depth order correct; close-up PNGs inspected.

## Failure clue

Box-and-arrow fallback, stair-stepped shading on curves, ticks stopping mid-surface, cables passing through parts.

## Provenance

repo:wheresryan22/anatomy SKILL.md

## Links

- part of [anatomy](../repo/wheresryan22--anatomy.md) (`repo:wheresryan22/anatomy`): method:explain-a-concept-as-a-crafted-isometric-physical-object provenance names 'wheresryan22 anatomy'
- uses [HTML](../format/html.md) (`format:html`): method:explain-a-concept-as-a-crafted-isometric-physical-object inputs names 'html'
- uses [SVG](../format/svg.md) (`format:svg`): method:explain-a-concept-as-a-crafted-isometric-physical-object summary names 'svg'

## Linked from

- [Isometric figure geometry audit](../verifier/isometric-figure-geometry-audit.md) (`verifier:isometric-figure-geometry-audit`) verifies this
