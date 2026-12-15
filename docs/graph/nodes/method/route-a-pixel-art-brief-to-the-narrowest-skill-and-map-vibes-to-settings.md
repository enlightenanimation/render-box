# Route a pixel-art brief to the narrowest skill and map vibes to settings

Method · `method:route-a-pixel-art-brief-to-the-narrowest-skill-and-map-vibes-to-settings`

A small router skill sends each request to the most specific asset skill, and a lookup table silently converts mood words or game references into palette, outline style, resolution and frame rate.

- Source: https://github.com/tolgrim-arch/pixelai-tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/skills/pixelai-core/SKILL.md
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: skill router, style translation table, vibe to palette
- 'skill router' also names, in rank order: `method:route-requests-to-a-skill-catalog-by-relevance-gate`, `method:route-skills-by-work-phase`

## When to use

A family of agent skills covers many asset kinds and users describe looks by feeling or by naming a game.

## Decide

Load the narrowest matching skill first and never ask the user to choose technical keys; ask one plain question only if a missing choice would make the result unusable.

## Inputs

User brief; the skill catalogue with explicit do-not-trigger lines; a vibe-to-settings table.

## Method

Write each skill's description with what it covers and the sibling skills it must not replace. In the core skill keep a routing list from request kinds to skills. Keep a table from phrases (cozy, Game Boy, dark metroidvania, lineless) to palette key, style, size and FPS. Apply defaults for open choices so one prompt yields a first asset.

## Expected artifact

A request handled by one specialised skill with concrete render settings.

## Check

Trigger evals select the intended skill; the chosen palette matches the stated vibe.

## Failure clue

Two overlapping skills both triggering; the user asked to pick palette keys.

## Provenance

Tolgrim-arch/PixelAI-Tools skills/pixelai-core/SKILL.md, skills/pixelai-vibe-palettes/SKILL.md @a7d04dde

## Links

- part of [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:route-a-pixel-art-brief-to-the-narrowest-skill-and-map-vibes-to-settings provenance names 'tolgrim arch pixelai tools'
