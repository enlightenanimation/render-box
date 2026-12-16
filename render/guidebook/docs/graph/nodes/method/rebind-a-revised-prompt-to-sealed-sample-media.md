# Rebind a revised prompt to sealed sample media

Method · `method:rebind-a-revised-prompt-to-sealed-sample-media`

After a meaning-preserving prompt change, repackage already validated samples with the new prompt while proving the media bytes did not change.

- Source: https://github.com/hokindeng/omni-reason/blob/1bd15db51f69e215bd903d4873ffe41cc9b9bf03/pipelines/tasks/tv2v/Task_434/scripts/rebind_prompt.py
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/hokindeng/omni-reason)
- Also called: prompt rebind, repackage dataset, sealed media

## When to use

Validated samples exist and only their instruction text needs revision.

## Decide

Do not rerender; copy samples create-only, swap the prompt, and re-derive evidence tied to the new prompt.

## Inputs

Validated sample folders with hashes, the parent commit and evidence hash, the revised prompt builder.

## Method

Check the parent evidence hash, copy each sample to a new output, verify media hashes equal the sealed ones, write the new prompt and metadata, recompute the sample fingerprint, and make the run resumable.

## Expected artifact

A new dataset version whose media are byte-identical to the validated ones with updated prompts.

## Check

Compare media SHA-256 before and after; validate metadata schema; the prompt matches the builder output.

## Failure clue

Rerendered media slipping in; outputs overwritten in place.

## Provenance

hokindeng/omni-reason Task_34 rebind_prompt_validation.py, Task_433 revise_validation_prompts.py, Task_434 rebind_prompt.py

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): method:rebind-a-revised-prompt-to-sealed-sample-media provenance names 'hokindeng omni reason'
