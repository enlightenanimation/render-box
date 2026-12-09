# Layer design tokens as primitive, semantic and component

Method · `method:layer-design-tokens-primitive-semantic-component`

Keep raw values in primitives, map purposes to them in semantic tokens, and let components read only semantic or component tokens, so a theme or brand change edits one layer.

- Also called: css variables, design tokens, three-layer tokens, token architecture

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

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`)
- uses [CSS](../format/css.md) (`format:css`)
- uses [JSON](../format/json.md) (`format:json`)

## Linked from

- [Sync a brand guideline document into tokens and prompt context](sync-a-brand-guideline-document-into-design-tokens-and-prompt-context.md) (`method:sync-a-brand-guideline-document-into-design-tokens-and-prompt-context`) uses this
- [HTML asset design-token conformance check](../verifier/html-asset-design-token-conformance.md) (`verifier:html-asset-design-token-conformance`) verifies this
