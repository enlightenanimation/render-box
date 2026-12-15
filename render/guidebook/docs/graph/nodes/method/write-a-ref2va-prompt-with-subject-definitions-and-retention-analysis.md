# Write a ref2va prompt with subject definitions and retention analysis

Method · `method:write-a-ref2va-prompt-with-subject-definitions-and-retention-analysis`

Structure a reference-to-video prompt as subject definitions bound to picture labels, a reference video used only for motion and camera, a one-line summary, a per-subject retention analysis and shot blocks.

- Source: https://github.com/kiteretsu77/codecopsd/blob/9a0e06b8d7b27ca5fa401c444006d5ace9d1fdad/README.md
- First published 2026-11-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/Kiteretsu77/CodecOPSD)
- Also called: motion reference, ref2va prompt, retention analysis, subject definitions

## When to use

Generating video from character, place and motion references.

## Decide

State per reference what is kept and what is ignored (a motion video real person and setting are not used).

## Inputs

Labelled pictures and videos, intended action and camera.

## Method

Define each subject with its label and visible traits; describe the motion reference and list what it does not contribute; write a one-line summary tagged as reference generation; add retention analysis per subject (fully preserved or reference only) with the traits kept; then shot descriptions with camera and sound.

## Expected artifact

A sectioned prompt text per example.

## Check

Output keeps listed traits; motion follows the reference without copying its people.

## Failure clue

Identity leak from the motion reference; subjects drifting from their pictures.

## Provenance

kiteretsu77/codecopsd assets/examples/minimax_h3_ref2va/*/prompt.txt

## Links

- alternative to [Label each reference by modality in a ref2va prompt](label-each-reference-by-modality-in-a-ref2va-prompt.md) (`method:label-each-reference-by-modality-in-a-ref2va-prompt`): adds explicit retention status per subject and states which parts of a reference video are excluded
- part of [CodecOPSD](../repo/kiteretsu77--codecopsd.md) (`repo:kiteretsu77/codecopsd`): method:write-a-ref2va-prompt-with-subject-definitions-and-retention-analysis provenance names 'kiteretsu77 codecopsd'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:write-a-ref2va-prompt-with-subject-definitions-and-retention-analysis provenance names 'minimax h3'
