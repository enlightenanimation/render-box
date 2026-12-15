# Describe a visual identity to agents as DESIGN.md

Method · `method:describe-a-visual-identity-to-agents-as-design-md`

Write a design system as one Markdown file: YAML tokens (colours, type, radii, spacing, components) give exact values and prose sections say why and how to apply them; lint it and diff versions as JSON.

- Source: https://github.com/google-labs-code/design.md/blob/a99ad1464276ee11fdf0ee875db579304eeed0e5/README.md
- First published 2026-04-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-labs-code/design.md)
- Also called: design system spec, design tokens for agents, design.md
- 'design md' also names, in rank order: `repo:google-labs-code/design.md`

## When to use

Coding agents must keep producing UI in one visual identity across sessions.

## Decide

Tokens are normative; prose explains use; components reference tokens rather than literals.

## Inputs

Brand colours, type scale, spacing, component styles, rationale.

## Method

1) Write front matter tokens. 2) Add sections (overview, colours, typography, components) explaining roles. 3) Reference tokens from components. 4) Lint for broken references and WCAG contrast. 5) Diff against the previous version for token and prose regressions.

## Expected artifact

DESIGN.md plus exported tokens (JSON, Tailwind config).

## Check

Lint reports no errors; diff shows no unintended regression.

## Failure clue

Components with raw hex values that bypass tokens.

## Provenance

https://github.com/google-labs-code/design.md/blob/a99ad1464276ee11fdf0ee875db579304eeed0e5/README.md ; https://github.com/google-labs-code/design.md/blob/a99ad1464276ee11fdf0ee875db579304eeed0e5/docs/spec.md

## Links

- part of [design.md](../repo/google-labs-code--design.md.md) (`repo:google-labs-code/design.md`): method:describe-a-visual-identity-to-agents-as-design-md expected_artifact names 'design md'

## Linked from

- [DESIGN.md lint and diff](../verifier/design-md-lint-and-diff.md) (`verifier:design-md-lint-and-diff`) verifies this
