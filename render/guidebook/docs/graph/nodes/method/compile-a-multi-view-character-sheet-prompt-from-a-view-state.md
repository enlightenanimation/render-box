# Compile a multi-view character-sheet prompt from a view state

Method · `method:compile-a-multi-view-character-sheet-prompt-from-a-view-state`

Generate the image prompt for a character turnaround from structured state: selected views become one panel line each, with scaffolding that changes for single versus multiple views and explicit facing directions.

- Source: https://github.com/ukr8b3g-cmyk/H3-Character-Sheet-Designer/blob/3be40ad73b94af0ce203e5e969cd9108b473a146/tests/test_reference13_prompt_contract.py
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/ukr8b3g-cmyk/H3-Character-Sheet-Designer)
- Also called: character turnaround prompt, multi-view prompt compiler, reference sheet prompt
- 'reference sheet prompt' also names, in rank order: `method:generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets`

## When to use

An image or video model must produce a consistent character reference sheet with chosen views.

## Decide

Compile from state, never hand-edit the full prompt; one region per selected view; single view drops all multi-view inventory language.

## Inputs

View list or preset, clothing mode, reference images present, optional per-view overrides.

## Method

Validate state; lay out panels; emit one Panel line per view; state counts (exactly one person per panel, one left and one right for hands/feet, empty garments in garment mode); spell out screen direction for left/right views; append reference plan.

## Expected artifact

Prompt text, layout, and round-trippable state JSON.

## Check

Contract tests assert required and forbidden phrases per preset; editing one view prompt changes only that panel.

## Failure clue

Single-view prompts that still say all views coexist produce duplicate figures; ambiguous left/right flips the pose.

## Provenance

ukr8b3g-cmyk/H3-Character-Sheet-Designer tests/test_reference13_prompt_contract.py, test_view_prompts.py @3be40ad

## Links

- part of [H3 Character Sheet Designer](../repo/ukr8b3g-cmyk--h3-character-sheet-designer.md) (`repo:ukr8b3g-cmyk/h3-character-sheet-designer`): method:compile-a-multi-view-character-sheet-prompt-from-a-view-state summary names 'turnaround'

## Linked from

- [Prompt contract tests](../verifier/prompt-contract-tests.md) (`verifier:prompt-contract-tests`) verifies this
