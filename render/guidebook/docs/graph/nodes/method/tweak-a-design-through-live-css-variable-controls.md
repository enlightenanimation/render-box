# Tweak a design through live CSS variable controls

Method · `method:tweak-a-design-through-live-css-variable-controls`

Wrap an HTML artifact in a side panel whose controls (accent, type scale, density, motion, theme) rewrite CSS custom properties live and persist to localStorage, so variants are explored without re-prompting.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/design-templates/tweaks/SKILL.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: design variants, live knobs, tweak panel
- 'tweak panel' also names, in rank order: `method:in-game-tweak-panel-writes-tuning-back-to-config`

## When to use

A user wants variants or side-by-side options of one design.

## Decide

Expose only a few meaningful knobs tied to tokens; persist choices.

## Inputs

An HTML artifact that uses custom properties for its tokens.

## Method

1) Identify the tokens that drive the look. 2) Add a panel with one control per token group. 3) On input, set the property on :root. 4) Save to localStorage and restore on load.

## Expected artifact

The same artifact with a live tweak panel.

## Check

Change each control: the page updates without reload and survives a refresh.

## Failure clue

Hard-coded colours bypass the variables so knobs do nothing.

## Provenance

nexu-io/open-design design-templates/tweaks/SKILL.md @cfd8c4fa

## Links

- part of [huashu-design](../repo/alchaincyf--huashu-design.md) (`repo:alchaincyf/huashu-design`): repo:alchaincyf/huashu-design summary names 'tweak panel'
- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:tweak-a-design-through-live-css-variable-controls provenance names 'nexu io open design'
- uses [HTML](../format/html.md) (`format:html`): method:tweak-a-design-through-live-css-variable-controls summary names 'html'
