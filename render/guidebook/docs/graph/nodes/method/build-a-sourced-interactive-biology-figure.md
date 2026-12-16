# Build a sourced interactive biology figure

Method · `method:build-a-sourced-interactive-biology-figure`

Make an interactive isometric SVG (optional WebGL) figure of anatomy, cells or pharmacology: literal structure, or a clearly labelled mechanical metaphor for a process, every number cited, accessible motion, a framed card and a live readout.

- Source: https://github.com/garinmckayl/anima/blob/ae5e5f98050cef7a7fb4cfdee3b4e3cc104e6f8b/SKILL.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/Garinmckayl/anima)
- Also called: anatomy svg, biology visualization, pharmacology figure

## When to use

An explainer or documentation needs an accurate biology visual.

## Decide

Literal anatomy for structures; metaphor only for processes and never implying it is literal; state weak evidence plainly.

## Inputs

Topic, sources (papers, PubChem), the closest example.

## Method

Open the closest example; draft structure; attach sources to each value; add controls (toggles, sliders) for the mechanism; respect reduced motion; build the standalone HTML in dark and light; check equivalence and patch-review tests.

## Expected artifact

Standalone HTML figure pages.

## Check

Every numeric claim has a citation; build reproduces; tests pass.

## Failure clue

Metaphor read as literal biology; unsourced representative values.

## Provenance

garinmckayl/anima SKILL.md, examples/*/build.mjs

## Links

- alternative to [Build a sourced visual explainer with proposal first and independent review](build-a-sourced-visual-explainer-with-proposal-and-independent-review.md) (`method:build-a-sourced-visual-explainer-with-proposal-and-independent-review`): domain-specific biology rules: literal anatomy versus labelled metaphor
- part of [anima](../repo/garinmckayl--anima.md) (`repo:garinmckayl/anima`): method:build-a-sourced-interactive-biology-figure provenance names 'garinmckayl anima'
- uses [HTML](../format/html.md) (`format:html`): method:build-a-sourced-interactive-biology-figure method names 'html'
- uses [SVG](../format/svg.md) (`format:svg`): method:build-a-sourced-interactive-biology-figure summary names 'svg'
