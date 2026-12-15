# Crop the full frame before acting on a contact-sheet critique

Method · `method:crop-the-full-frame-before-acting-on-a-contact-sheet-critique`

Treat a model's critique of a downscaled contact sheet as a lead: crop the flagged region at full resolution and ask one precise question, and check element entrance times before believing 'missing'.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-show-reel/references/craft-qa.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: VLM critique triage, contact sheet review
- 'contact sheet review' also names, in rank order: `verifier:frame-sheet-review-per-timeline-beat`, `verifier:sprite-sheet-inspect-and-contact-sheet-ladder`, `method:director-review-rounds-on-contact-sheets-then-on-the-exported-video`, `verifier:blender-animation-contact-sheet-acceptance-gate`

## When to use

A vision model reviews a contact sheet or downscaled frames of a render.

## Decide

Change geometry or materials only after the full-resolution crop confirms the finding.

## Inputs

Contact sheet, the source frames, the scene timeline.

## Method

For each flagged item, crop it from the full-resolution frame and ask one narrow question; for 'element missing', compare the sampled time with the element's entrance; remember a sheet checks composition and order, never pacing, flicker or sync.

## Expected artifact

A confirmed or dismissed finding per flag, with the crop as evidence.

## Check

Each acted-on finding has a crop showing the defect.

## Failure clue

Edits made for artefacts of downscaling; 'missing' elements that simply had not entered yet.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/omh-show-reel/references/render-qa-delivery.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:crop-the-full-frame-before-acting-on-a-contact-sheet-critique provenance names 'rlaope oh my hermes'
