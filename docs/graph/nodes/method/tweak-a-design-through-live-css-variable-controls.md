# Tweak a design through live CSS variable controls

Method · `method:tweak-a-design-through-live-css-variable-controls`

Wrap an HTML artifact in a side panel whose controls (accent, type scale, density, motion, theme) rewrite CSS custom properties live and persist to localStorage, so variants are explored without re-prompting.

- Also called: design variants, live knobs, tweak panel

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

- part of [huashu-design](../repo/alchaincyf--huashu-design.md) (`repo:alchaincyf/huashu-design`)
- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`)
- uses [HTML](../format/html.md) (`format:html`)
