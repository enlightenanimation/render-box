# Type into a phone field only after target read-back

Method · `method:type-into-a-phone-field-only-after-target-read-back`

When an agent drives a phone UI, batch the steps that open a field with the fill, let the fill confirm the focused field is the intended one and read the text back, and treat a refusal as nothing typed.

- Source: https://github.com/josssphzhou/poki/blob/f2ad2cce6f467edf19a46c45894c8e21de293fbc/skills/poki-mcp/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/JosssphZhou/poki)
- Also called: fill read back, iphone agent typing, phone computer use

## When to use

An agent enters text or submits forms on a touch device through screen-reading tools.

## Decide

Send decided text in one batch with submit; when the field cannot be confirmed, re-read the screen instead of retrying blindly.

## Inputs

Device connection, the current screen tree, the exact text to send.

## Method

Observe the screen and copy exact labels. Batch: tap or open the field, then fill with the literal text and submit when Return sends. The fill confirms the edited field matches the target and reads the text back. On a field-confirmation error assume nothing was sent, re-read the screen, and retry against the new reference. Verify the final screen after the task.

## Expected artifact

Text entered in the intended field, confirmed by read-back.

## Check

Read-back text equals the requested text and only the target row changed.

## Failure clue

Text lands in the next row after a list moves, or a retry duplicates a message.

## Provenance

josssphzhou/poki skills/poki-mcp/SKILL.md

## Links

- part of [Poki](../repo/josssphzhou--poki.md) (`repo:josssphzhou/poki`): method:type-into-a-phone-field-only-after-target-read-back provenance names 'josssphzhou poki'
