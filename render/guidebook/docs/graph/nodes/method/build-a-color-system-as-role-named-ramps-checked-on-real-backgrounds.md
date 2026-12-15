# Build a colour system as role-named ramps checked on real backgrounds

Method · `method:build-a-color-system-as-role-named-ramps-checked-on-real-backgrounds`

A small set of perceptual ramps named by role (surface, text, action, status), generated and converted in modern colour formats, with contrast verified against the backgrounds each colour actually renders on.

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/.agents/skills/better-colors/SKILL.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: contrast check, palette generation, semantic color tokens
- 'contrast check' also names, in rank order: `verifier:design-md-lint-and-diff`

## When to use

A project needs a palette, semantic tokens, colour conversion or contrast fixes.

## Decide

Name tokens by role not hue; check contrast where the colour is used, not on white.

## Inputs

Brand colours, existing tokens, light/dark requirements.

## Method

Generate ramps in a perceptual space; assign roles; name tokens; convert formats; check contrast per real foreground/background pair; fix failing pairs by moving along the ramp.

## Expected artifact

Token file with role-named ramps and documented contrast pairs.

## Check

Every text/background pair meets its contrast target in both themes.

## Failure clue

A bag of swatches with no roles; contrast checked only against white.

## Provenance

genex-games/genex-desktop .agents/skills/better-colors/SKILL.md and .claude/skills/better-colors/*.md (from jakubkrehel/skills)

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:build-a-color-system-as-role-named-ramps-checked-on-real-backgrounds provenance names 'genex games genex desktop'
