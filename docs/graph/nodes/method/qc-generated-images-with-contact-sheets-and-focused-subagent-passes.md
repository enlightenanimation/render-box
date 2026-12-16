# QC generated images with contact sheets and focused sub-agent passes

Method · `method:qc-generated-images-with-contact-sheets-and-focused-subagent-passes`

Review generated image sets by rendering labelled contact sheets in batches, giving each sub-agent one prompt file and one batch, requiring it to open every sheet and return JSON with one entry per sheet, then running narrow passes (limb count, proportion, rating) where general review misses defects.

- Source: https://github.com/wquguru/shisei/blob/6e22358bab73c51eeae0615030635ace199169f8/CHANGELOG.md
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/wquguru/shisei)
- Also called: contact sheet qc, limb count check, pose reference qc, subagent image review

## When to use

Hundreds of generated images need defect review before publishing.

## Decide

Flags are suggestions a person confirms; focused passes make the reviewer write evidence (each limb traced to a joint) before judging.

## Inputs

Contact sheets with set id, expected content and view labels; prompt files; batch lists.

## Method

Generate sheets per mode; split into batch files; launch a reviewer per batch with prompt, batch and output path; reviewer reads only below the prompt's divider, opens every sheet, writes JSON; validate JSON parses and covers every line; merge flags; a person confirms into a manual fail list; rerun focused passes on passed views.

## Expected artifact

Per-batch JSON verdicts, merged QC table, manual fail list.

## Check

Coverage equals batch length; known misses (three-armed figure) caught by the focused pass.

## Failure clue

Reviewer judges from file names; a general pass approves an extra limb because both hands match the pose name.

## Provenance

wquguru/shisei .claude/agents/qc-reviewer.md, docs/qc/review_prompt.md, limbs_prompt.md, rating_prompt.md

## Links

- part of [Shisei](../repo/wquguru--shisei.md) (`repo:wquguru/shisei`): method:qc-generated-images-with-contact-sheets-and-focused-subagent-passes provenance names 'wquguru shisei'
