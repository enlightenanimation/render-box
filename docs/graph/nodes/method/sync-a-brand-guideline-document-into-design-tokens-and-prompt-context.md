# Sync a brand guideline document into tokens and prompt context

Method · `method:sync-a-brand-guideline-document-into-design-tokens-and-prompt-context`

Treat one brand guidelines Markdown file as the source of truth, generate design tokens from it, and inject a compact brand summary into every content or image prompt.

- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/a3cceff753ff78e86908584bf1c36e4fbfb4365b/.claude/skills/brand/references/update.md
- First published 2025-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)
- Also called: brand context injection, brand guidelines, brand tokens, brand voice
- 'brand guidelines' also names, in rank order: `skill:render-box-brand-identity-and-style-guide`

## When to use

Several agents produce branded copy, images or pages and drift from the brand.

## Decide

Edit the guideline file only; tokens and prompt context are derived; stop if hand-made token files already exist.

## Inputs

Brand guideline Markdown (voice, palette, type, logo rules), asset folder.

## Method

Write the guideline from a template (voice framework, messaging, palette, typography, logo usage). Run the sync to produce token JSON and CSS, refusing to overwrite unmanaged theme files. Before generating content, inject the brand context block into the prompt. Validate each produced asset for naming, size and colour against the guideline.

## Expected artifact

docs/brand-guidelines.md, assets/design-tokens.{json,css}, validated assets.

## Check

Asset validator passes; extracted dominant colours fall within the palette; copy passes the voice checklist.

## Failure clue

Tokens edited by hand and overwritten on the next sync; prompts missing brand context; off-palette generated images.

## Provenance

nextlevelbuilder/ui-ux-pro-max-skill .claude/skills/brand/{SKILL.md,scripts/*.cjs,references/*.md}

## Links

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`): method:sync-a-brand-guideline-document-into-design-tokens-and-prompt-context provenance names 'nextlevelbuilder ui ux pro max skill'
- uses [Layer design tokens as primitive, semantic and component](layer-design-tokens-primitive-semantic-component.md) (`method:layer-design-tokens-primitive-semantic-component`): method:sync-a-brand-guideline-document-into-design-tokens-and-prompt-context summary names 'design tokens'
