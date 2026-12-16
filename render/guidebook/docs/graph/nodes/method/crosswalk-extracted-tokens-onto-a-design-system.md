# Crosswalk extracted tokens onto a design system with an unmatched list

Method · `method:crosswalk-extracted-tokens-onto-a-design-system`

Lift colours, type, spacing, radius and shadow from source code, a Figma tree or screenshots into one token bag with source and usage trails, map it deterministically onto the target design system, and list unmatched tokens instead of inventing targets.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/atoms/token-map/SKILL.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: design tokens, figma to design system, token mapping
- 'design tokens' also names, in rank order: `skill:render-box-ui-screen-and-design-system`, `method:layer-design-tokens-primitive-semantic-component`, `method:record-an-incumbent-design-system-as-a-tokened-design-md`, `method:turn-reference-looks-into-a-code-drawable-style-preset`

## When to use

Migrating an existing product or Figma file into a design system, or importing a brand.

## Decide

Infer semantic roles for anonymous tokens from usage evidence before mapping; anything without a target goes to unmatched.json for a person.

## Inputs

Source tokens (code CSS/theme files, Figma tokens, screenshots), target DESIGN.md and tokens.css.

## Method

1) Extract tokens with value, sources[] (file:line) and usage[]. 2) Infer each token's role from node paths, component names, states and nearby text. 3) Map colours, typography and spacing to target tokens. 4) Write the crosswalk files and unmatched.json with reasons. 5) Generate against the mapped tokens.

## Expected artifact

token-map/*.json crosswalks plus unmatched.json; a design-system package with manifest.json, DESIGN.md and tokens.css.

## Check

Every mapped target exists in the design system; unmatched entries carry a reason; manifest guard passes.

## Failure clue

New target tokens appear that the design system never defined; roles guessed from raw hex alone.

## Provenance

nexu-io/open-design plugins/_official/atoms/{design-extract,figma-extract,token-map}/SKILL.md and design-systems/_schema/AGENTS.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:crosswalk-extracted-tokens-onto-a-design-system provenance names 'nexu io open design'
