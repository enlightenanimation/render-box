# Design a cinematic title from a numbered lettering catalogue

Method · `method:design-a-cinematic-title-from-a-numbered-lettering-catalog`

Design a film title wordmark and title frame by picking from numbered Chinese and English lettering styles, opening the actual sample images, preserving any supplied text, lettering draft or scene, and generating only the missing parts.

- Source: https://github.com/WoYun520/gif-factory/blob/e89003a4a6ca4fd0e9e39c8859851b58c82bc368/skills/cinematic-title-lettering/assets/style-catalog/handwriting/scene-prompts.json
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/WoYun520/gif-factory)
- Also called: hand lettered wordmark, movie title lettering, title card design

## When to use

A short film, reel or poster needs a stylised title wordmark or a title frame with scene.

## Decide

Separate assets to use as-is from style references; letter the exact title; regenerate only what is missing or what the user asks to change.

## Inputs

title text, optional scene image, optional lettering draft, the style catalogue with stored prompts

## Method

Pick a catalogue entry and open its sample. For English titles prepare real font files and set the type, then add decorative strokes. For handwritten Chinese titles generate a white-background draft in the chosen style, validate against stored calibration prompts, then compose with the scene. Keep the stored prompt and hash with each output.

## Expected artifact

a wordmark and a horizontal title frame, or three vertical promo frames

## Check

the exact title characters appear without errors; style matches the chosen catalogue sample

## Failure clue

the image model rewriting or misspelling the title; a reference scene copied instead of used for style

## Provenance

WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/SKILL.md; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/english-titles/prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/film-title-examples/prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/style-catalog/handwriting/calibration-prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/style-catalog/handwriting/scene-prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/style-catalog/handwriting/validation/current-prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/style-catalog/handwriting/validation/prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/style-catalog/new-prompts.json; WoYun520/gif-factory@e89003a4a6 skills/cinematic-title-lettering/assets/style-catalog/selected-prompts.json

## Links

- part of [gif-factory](../repo/woyun520--gif-factory.md) (`repo:woyun520/gif-factory`): method:design-a-cinematic-title-from-a-numbered-lettering-catalog provenance names 'woyun520 gif factory'
