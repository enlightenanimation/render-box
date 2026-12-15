# Render the answer inside the output video

Method · `method:render-the-answer-inside-the-output-video`

Express classification, question answering, multiple choice or scoring as a video edit: keep the input unchanged and draw the answer in a fixed banner, corner label, gauge or outline.

- Source: https://github.com/hokindeng/omni-reason/tree/1bd15db51f69e215bd903d4873ffe41cc9b9bf03
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/hokindeng/omni-reason)
- Also called: answer banner, overlay label, video QA as video, video-native answer

## When to use

A task whose natural output is a label, choice, number or short text must be posed to a video-output model.

## Decide

Fix one answer location and style (bottom banner, top-left label, side panel, outline on the correct option card) and forbid every other change.

## Inputs

Source clip, question or option list, the correct answer, a fixed text/marker style.

## Method

Write the prompt to name the answer region and style, require the full timeline and all other pixels unchanged, and for choices draw the options into the frame so the answer is a mark on one of them.

## Expected artifact

An output clip identical to the input except for the answer drawn in the declared region.

## Check

Diff output against input outside the answer region (should be near zero); OCR or detect the answer region and compare with the key.

## Failure clue

Answer drawn in varying places, edits leaking into the scene, dropped or re-timed frames.

## Provenance

hokindeng/omni-reason TV2V prompts Task_311, 365, 398, 506, 552, 566, 633, 669

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): method:render-the-answer-inside-the-output-video provenance names 'hokindeng omni reason'
