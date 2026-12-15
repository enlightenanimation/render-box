# Plan font coverage by script, weight and style before rendering

Method · `method:plan-font-coverage-by-script-weight-and-style-before-rendering`

List every script, weight and style a template can receive (including user data and emoji), map each to a loaded font, name those families in CSS, and keep the font list as a module-level constant.

- Source: https://github.com/kane50613/takumi/blob/ff33d6d5ca6320e387c0236da664d65713cc9a2a/.agents/skills/takumi-fonts/SKILL.md
- First published 2025-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/kane50613/takumi)
- Also called: CJK fonts, emoji rendering, font coverage, font fallback, tofu

## When to use

A renderer that never reads system fonts draws empty boxes, wrong weights or broken emoji.

## Decide

Coverage is a property of the data, not the fixed text: plan for every script the data may contain.

## Inputs

Template; samples of the data it renders; font sources (hosted, bundled bytes, Google Fonts subsets); emoji source.

## Method

Write the list of script/weight/style triples and whether emoji can appear. Choose a source per family (subset download, hosted file, or bytes read once for offline/CI). List variable fonts once without a weight. Put each family into the CSS font-family stack in fallback order. Choose emoji from a colour font to keep a CDN out of the render. Render samples in every script.

## Expected artifact

A module-level font list and CSS stacks that cover every expected character.

## Check

Renders of CJK, Arabic, Devanagari and emoji samples show no tofu boxes; weights match the design.

## Failure clue

Fonts loaded per request; a family name in CSS that matches no loaded font; emoji fetched from a CDN failing the render.

## Provenance

kane50613/takumi .agents/skills/takumi-fonts/SKILL.md @ff33d6d5

## Links

- part of [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`): method:plan-font-coverage-by-script-weight-and-style-before-rendering provenance names 'kane50613 takumi'
