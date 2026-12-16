# Bind prompt clarifications to source rows and hashes

Method · `method:bind-prompt-clarifications-to-source-rows-and-hashes`

Fix ambiguous or truncated upstream instructions with a versioned, human-checked record per source row, hash-checked at load, keeping the publisher text as provenance.

- Source: https://github.com/hokindeng/omni-reason/blob/1bd15db51f69e215bd903d4873ffe41cc9b9bf03/pipelines/tasks/tv2v/Task_152/src/pipeline/prompt_policy.py
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/hokindeng/omni-reason)
- Also called: ambiguous instruction, dataset prompt repair, prompt clarification

## When to use

Upstream dataset instructions are ambiguous, truncated or wrapped in QA phrasing, so input plus prompt does not determine the target.

## Decide

Replace only the rows that fail, from inspection of synchronized input and target frames, and never invent content beyond what the target shows.

## Inputs

Upstream rows with their indices and original prompts; frames of input and target; a coordinate convention.

## Method

Write a clarification file (schema version, policy, coordinate convention, records with row index, expected original prompt, clarified prompt); load it only if its hash matches the pinned value and each record's original prompt matches; strip wrapper phrases deterministically.

## Expected artifact

A clarification ledger and emitted prompts that unambiguously specify the visible transformation.

## Check

Hash mismatch or original-prompt mismatch fails closed; spot-check clarified rows against frames.

## Failure clue

Clarifications that silently drift from the row they patch; screen-vs-anatomical left/right unstated.

## Provenance

hokindeng/omni-reason Task_152/153 prompt_policy.py and verification/prompt_clarifications.json; Task_349; Task_40

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): method:bind-prompt-clarifications-to-source-rows-and-hashes provenance names 'hokindeng omni reason'
