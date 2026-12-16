# Composite stop motion from generated transparent asset sheets

Method · `method:composite-stop-motion-from-generated-transparent-asset-sheets`

Make a handmade-material short by generating transparent character, action, prop and fx sheets in one fixed style, slicing them into cells with anchors, and moving them in Python on twos over opaque generated backgrounds.

- Source: https://github.com/lemomo-ai/lemo-animi/blob/13f11846500b184ff53aaaa2023b723b01ea6f3e/plugin/skills/lemo-animi/SKILL.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-animi)
- Also called: claymation from image model, lemo-animi, sprite sheet compositing, stop-motion short
- 'lemo animi' also names, in rank order: `repo:lemomo-ai/lemo-animi`
- 'stop motion short' also names, in rank order: `pipeline:stop-motion`

## When to use

A short animated film in a craft look (clay, felt, paper, cardboard) from a one-line story.

## Decide

Image generation sets the look, code makes it move: effects are generated images, code only relights; text is set by code, never drawn by the model.

## Inputs

Story, style id, length, size; character sheet as reference for every other sheet.

## Method

Plan story skeleton, beats and shot list with seconds; generate character sheets and key backgrounds first; generate one 8-cell action sheet per action and 2x2 close-up sheets; check, slice and anchor cells; composite shots in code at one character scale; place foley per contact; render; review contact sheets and frames at cuts; fix and re-render.

## Expected artifact

An mp4 with optional subtitles, a contact sheet and a production log.

## Check

Frame sheets at every cut; asset minimums met for the length; sound check numbers quoted.

## Failure clue

Character drift between sheets, pasted payoff objects, code-drawn effects, holds with nothing moving.

## Provenance

lemo-animi plugin/skills/lemo-animi/SKILL.md

## Links

- part of [lemo-animi](../repo/lemomo-ai--lemo-animi.md) (`repo:lemomo-ai/lemo-animi`): method:composite-stop-motion-from-generated-transparent-asset-sheets provenance names 'lemo animi'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in lemomo-ai/lemo-animi at 13f11846500b: plugin/skills/lemo-animi/SKILL.md names 'ffmpeg'
- uses [python](../tool/python.md) (`tool:python`): method:composite-stop-motion-from-generated-transparent-asset-sheets summary names 'python'

## Linked from

- [Stop-motion short must-pass review](../verifier/stop-motion-short-must-pass-review.md) (`verifier:stop-motion-short-must-pass-review`) verifies this
