# Read a screen capture through its contact sheet and transcript

Method · `method:read-a-screen-capture-through-its-contact-sheet-and-transcript`

Have an agent read a narrated screen recording via its summary, contact sheet, transcript and marked frames rather than the full video.

- Source: https://github.com/anomalyco/hex/blob/7736c0df33b93770abafb91aa322b92cd5975477/docs/cli.md
- First published 2026-07-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/hex)
- Also called: annotated capture, contact sheet, screen recording for agents
- 'contact sheet' also names, in rank order: `op:image.sheet`, `verifier:animation-contact-hook-phone-sheet-qa`, `method:cut-a-mod-showcase-video-from-contact-sheets`

## When to use

A person shows a problem by recording the screen while talking and drawing.

## Decide

Start from summary and contact sheet; open frames only where marks or speech point.

## Inputs

Capture bundle: summary.md, contact-sheet.png, frames/, transcript.

## Method

Read summary; view contact sheet; align transcript times to frames; open frames with red marks; act.

## Expected artifact

Understanding of the request with frame references.

## Check

Cited frames contain the marks the person drew.

## Failure clue

Reading only the transcript and missing what was pointed at.

## Provenance

github.com/anomalyco/hex skills/hex-annotate

## Links

- part of [Hex](../repo/anomalyco--hex.md) (`repo:anomalyco/hex`): method:read-a-screen-capture-through-its-contact-sheet-and-transcript provenance names 'anomalyco hex'
