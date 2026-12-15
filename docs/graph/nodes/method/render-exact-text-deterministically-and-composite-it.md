# Render must-be-exact text in code and composite it over generated media

Method · `method:render-exact-text-deterministically-and-composite-it`

Text that must be letter-perfect (prices, CTAs, legal lines, end cards) is rendered from a JSON payload with strict template variables through a headless browser or Pillow onto a transparent PNG and composited, never generated.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-text-overlay/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: legal super composite, letter-perfect captions, text overlay

## When to use

Generated media needs text that must read exactly, in any script.

## Decide

Never trust a generation model with exact type; render it deterministically and composite.

## Inputs

Payload JSON (text or rich HTML/CSS layer, box, style, variables), base media.

## Method

Describe one overlay per payload; substitute variables strictly so a missing one fails the render; render with an installed Chromium-family browser (or Pillow for plain text layers, with shaping libraries for RTL scripts); embed the payload JSON in the PNG for provenance; composite over the image or video.

## Expected artifact

A transparent PNG overlay with its payload embedded, and the composited asset.

## Check

Read the text back from the overlay (OCR or payload) and compare with the source string; check RTL shaping is present when needed.

## Failure clue

Fallback renderer used for an RTL script without shaping support, giving disconnected glyphs.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-text-overlay/SKILL.md

## Links

- alternative to [Format in-image text as glyph prompts with colour and font tokens](format-in-image-text-as-glyph-prompts-with-colour-and-font-tokens.md) (`method:format-in-image-text-as-glyph-prompts-with-colour-and-font-tokens`): renders text deterministically instead of asking the image model to draw it
- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:render-exact-text-deterministically-and-composite-it provenance names 'scenario labs skills'
