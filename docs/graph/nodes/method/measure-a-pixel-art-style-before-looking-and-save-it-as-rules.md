# Measure a pixel-art style before looking and save it as rules

Method · `method:measure-a-pixel-art-style-before-looking-and-save-it-as-rules`

Measure the user's pixel art with a script first (scale, palette, outline, dithering, light; GIF timing and holds), look once only for what numbers cannot tell, and save a named style profile for later generations.

- Source: https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-analyze/SKILL.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/lexingel/pixellab-game-art)
- Also called: palette extraction, pixel art style analysis, style profile

## When to use

New generated assets must match an existing game's pixel-art style.

## Decide

Numbers first, one look second.

## Inputs

PNG, GIF or folder of the user's art.

## Method

1) Run the style analyser to get scale, palette, outline, shading, dithering and animation timing. 2) Look once at the native-scale sheet for genre, mood, proportions and view. 3) Map both into generation parameters and prompt rules. 4) Save as a named style and use it as the default.

## Expected artifact

analysis.json, palette.png and a saved style profile.

## Check

A test generation under the profile matches palette size and outline of the source.

## Failure clue

Reading the image before measuring, and guessing scale wrong.

## Provenance

https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-analyze/SKILL.md

## Links

- part of [pixellab-game-art](../repo/lexingel--pixellab-game-art.md) (`repo:lexingel/pixellab-game-art`): method:measure-a-pixel-art-style-before-looking-and-save-it-as-rules provenance names 'lexingel pixellab game art'
