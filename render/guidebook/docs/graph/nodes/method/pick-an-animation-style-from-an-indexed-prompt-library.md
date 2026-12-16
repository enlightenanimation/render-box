# Pick an animation style from an indexed prompt library

Method · `method:pick-an-animation-style-from-an-indexed-prompt-library`

Search a small index of style prompts by tag, load only the chosen prompt and its reference still, fill its placeholders, and build the animation as a seeded function of time, then check first, middle and last frames.

- Source: https://github.com/xiaoyecodes/code-animation-prompts/blob/2e6396abb45c2d183e91bc5a6583597411860217/skills/code-animation-prompts/SKILL.md
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/XiaoyeCodes/code-animation-prompts)
- Also called: code animation prompts, motion style picker, style library
- 'code animation prompts' also names, in rank order: `repo:xiaoyecodes/code-animation-prompts`
- 'style library' also names, in rank order: `method:extract-a-reusable-style-config-from-reference-media`

## When to use

A code animation or HTML motion piece needs a definite visual style chosen from many.

## Decide

Give the user two or three matches when only a mood is given; split roles between main style, motion and layout instead of stacking every constraint.

## Inputs

Content, duration, aspect, frame rate, a style id or mood words.

## Method

Query the index, never load the whole library. Read the selected prompt and still; state when a style has no still. Fill placeholders and keep the style-defining features. Drive every frame from t in seconds with a fixed random seed; centralise copy, colour and timing.

## Expected artifact

An editable HTML/Canvas/SVG or Three.js project and, if asked, an MP4.

## Check

Render the same t twice for identical frames, different t for motion; inspect first, middle, last frames and transitions for overflow, black frames and missing images; check MP4 size, length, fps and audio.

## Failure clue

Inconsistent export: animation tied to wall clock or unseeded randomness; claimed video delivered as HTML only.

## Provenance

https://github.com/xiaoyecodes/code-animation-prompts/blob/main/skills/code-animation-prompts/SKILL.md

## Links

- part of [code-animation-prompts](../repo/xiaoyecodes--code-animation-prompts.md) (`repo:xiaoyecodes/code-animation-prompts`): method:pick-an-animation-style-from-an-indexed-prompt-library provenance names 'xiaoyecodes code animation prompts'

## Linked from

- [Direct a ten-second code motion film from a style signature prompt](direct-a-ten-second-code-motion-film-from-a-style-signature-prompt.md) (`method:direct-a-ten-second-code-motion-film-from-a-style-signature-prompt`) alternative to this
