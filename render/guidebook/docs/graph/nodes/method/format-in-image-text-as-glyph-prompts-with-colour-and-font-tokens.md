# Format in-image text as glyph prompts with colour and font tokens

Method · `method:format-in-image-text-as-glyph-prompts-with-colour-and-font-tokens`

For a model with a glyph text encoder, write each text span as Text "..." followed by a nearest-named colour token and a font token from the encoder vocabulary.

- Source: https://github.com/tencent-hunyuan/hy-worldplay/blob/033ec318b275c5db8130459a964a1d6206f0bcab/hyvideo/models/text_encoders/byT5/format_prompt.py
- First published 2025-12-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tencent-Hunyuan/HY-WorldPlay)
- Also called: byt5 glyph prompt, text rendering prompt

## When to use

Generated video or image must show exact words in a chosen colour and font.

## Decide

Quote the literal text and map hex colours to the nearest named colour the encoder knows.

## Inputs

Text spans with hex colour and font family.

## Method

Convert hex to RGB, find the nearest CSS colour name by squared distance, look up its token index, look up the font token, and emit Text "span" with the attribute tokens joined.

## Expected artifact

Glyph prompt string fed to the ByT5 branch.

## Check

OCR the rendered frame and compare words; sample the glyph colour against the requested hex.

## Failure clue

Misspelled glyphs or a colour far from request because an unknown name fell outside the token table.

## Provenance

repo:tencent-hunyuan/hy-worldplay hyvideo/models/text_encoders/byT5/format_prompt.py

## Links

- part of [HY-WorldPlay](../repo/tencent-hunyuan--hy-worldplay.md) (`repo:tencent-hunyuan/hy-worldplay`): method:format-in-image-text-as-glyph-prompts-with-colour-and-font-tokens provenance names 'tencent hunyuan hy worldplay'

## Linked from

- [Render must-be-exact text in code and composite it over generated media](render-exact-text-deterministically-and-composite-it.md) (`method:render-exact-text-deterministically-and-composite-it`) alternative to this
