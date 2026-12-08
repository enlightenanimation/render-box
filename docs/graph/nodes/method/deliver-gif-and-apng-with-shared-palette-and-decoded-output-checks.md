# Deliver GIF and APNG animations verified on the decoded output

Method · `method:deliver-gif-and-apng-with-shared-palette-and-decoded-output-checks`

For GIF, APNG and sprite deliverables: keep physical cause and effect, treat seamless loops as acceptance tests, diagnose before one retry, and verify palette and transparency on the decoded file.

- Source: https://github.com/miles990/video-gif-studio/blob/68ca4f142d96ea7ff3e7ba148734cc52c716bc3f/SKILL.md
- Also called: apng, gif export, seamless loop, sprite sheet

## When to use

An animation, character loop or game sprite export is requested as GIF, APNG, frames or sheet.

## Decide

Never hide a bad loop join with a cut, ping-pong or ghost blend; metrics prove thresholds, not natural motion; an unresolved defect ships only as a labelled preview.

## Inputs

Brief or source media; motion provider.

## Method

Plan; generate motion; clean and matte; build contact, hook and phone sheets; check loop join and palette; export; decode and recheck.

## Expected artifact

Animation export plus contact sheets and a QA report in a new run folder.

## Check

Decoded GIF passes palette, transparency and loop checks; QA report has no FAIL.

## Failure clue

Transparency fringes or palette flicker show only after decoding, not in source PNGs.

## Provenance

https://github.com/miles990/video-gif-studio/blob/68ca4f142d96ea7ff3e7ba148734cc52c716bc3f/SKILL.md

## Links

- part of [Video GIF Studio](../repo/miles990--video-gif-studio.md) (`repo:miles990/video-gif-studio`)
- uses [APNG](../format/apng.md) (`format:apng`)
- uses [GIF](../format/gif.md) (`format:gif`)
- uses [Animation QA through contact, hook and phone sheets with a report](../verifier/animation-contact-hook-phone-sheet-qa.md) (`verifier:animation-contact-hook-phone-sheet-qa`)

## Linked from

- [Animation QA through contact, hook and phone sheets with a report](../verifier/animation-contact-hook-phone-sheet-qa.md) (`verifier:animation-contact-hook-phone-sheet-qa`) verifies this
