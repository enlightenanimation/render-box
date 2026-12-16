# Layer design tokens as primitive, semantic and component

Method · `method:layer-design-tokens-primitive-semantic-component`

Keep raw values in primitives, map purposes to them in semantic tokens, and let components read only semantic or component tokens, so a theme or brand change edits one layer.

- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/a3cceff753ff78e86908584bf1c36e4fbfb4365b/.claude/skills/design-system/references/token-architecture.md
- First published 2025-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)
- Also called: css variables, design tokens, three-layer tokens, token architecture
- 'design tokens' also names, in rank order: `skill:render-box-ui-screen-and-design-system`, `method:crosswalk-extracted-tokens-onto-a-design-system`, `method:record-an-incumbent-design-system-as-a-tokened-design-md`, `method:turn-reference-looks-into-a-code-drawable-style-preset`

## When to use

A UI, slide set or asset family needs consistent colour, type and spacing that can be re-themed.

## Decide

Components never reference a primitive or a literal; states and variants are named tokens.

## Inputs

Brand palette and type, spacing scale, component list with states.

## Method

Write primitives (blue-600, space-4), semantic aliases (primary, surface, on-primary) pointing at primitives, component tokens (button-bg) pointing at semantics. Generate CSS variables and a Tailwind theme from one JSON source; define every state (hover, focus, disabled) as tokens; validate that assets reference only tokens.

## Expected artifact

design-tokens.json and design-tokens.css plus component specs.

## Check

Token validator finds no literal values in components or HTML assets; switching a semantic alias re-themes every component.

## Failure clue

Hex codes inside components, states styled ad hoc, dark mode done by per-component overrides.

## Provenance

nextlevelbuilder/ui-ux-pro-max-skill .claude/skills/design-system/{SKILL.md,references/token-architecture.md,scripts/generate-tokens.cjs}

## Links

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`): method:layer-design-tokens-primitive-semantic-component provenance names 'nextlevelbuilder ui ux pro max skill'
- uses [CSS](../format/css.md) (`format:css`): method:layer-design-tokens-primitive-semantic-component method names 'css'
- uses [JSON](../format/json.md) (`format:json`): method:layer-design-tokens-primitive-semantic-component method names 'json'

## Linked from

- [Sync a brand guideline document into tokens and prompt context](sync-a-brand-guideline-document-into-design-tokens-and-prompt-context.md) (`method:sync-a-brand-guideline-document-into-design-tokens-and-prompt-context`) uses this
- [HTML asset design-token conformance check](../verifier/html-asset-design-token-conformance.md) (`verifier:html-asset-design-token-conformance`) verifies this
