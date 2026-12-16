# Label each reference by modality in a ref2va prompt

Method · `method:label-each-reference-by-modality-in-a-ref2va-prompt`

For reference-to-video-with-audio generation, refer to attachments only by numbered per-modality labels and write a sectioned prompt.

- Source: https://github.com/invoke-ai/invokeai/blob/254193564d7f51809c57b3a46e512a1a39f08d07/invokeai/app/services/shared/sqlite_migrator/migrations/migration_2026_09_07_add_minimax_h3_ref2va_system_prompt.py
- First published 2022-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/invoke-ai/InvokeAI)
- Also called: MiniMax H3 ref2va, Picture 1 Video 1 Audio 1, reference labels

## When to use

Generating video from several image, video and audio references.

## Decide

Number references per modality in attachment order (Picture i, Video k, Audio j, a video soundtrack counted as audio) and use only those labels.

## Inputs

Ordered reference list; free-form user description.

## Method

Rewrite the description into the sectioned structure the model responds to, assigning each reference a role by its label and inventing nothing about reference content.

## Expected artifact

A structured prompt whose every reference mention is a valid label.

## Check

Each label resolves to an attachment; no reference content claimed beyond what the user stated.

## Failure clue

Mixed numbering across modalities; describing reference media the model never saw.

## Provenance

invoke-ai/invokeai migration_2026_09_07_add_minimax_h3_ref2va_system_prompt.py

## Links

- part of [invokeai](../repo/invoke-ai--invokeai.md) (`repo:invoke-ai/invokeai`): method:label-each-reference-by-modality-in-a-ref2va-prompt provenance names 'invoke ai invokeai'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:label-each-reference-by-modality-in-a-ref2va-prompt provenance names 'minimax h3'

## Linked from

- [Write a ref2va prompt with subject definitions and retention analysis](write-a-ref2va-prompt-with-subject-definitions-and-retention-analysis.md) (`method:write-a-ref2va-prompt-with-subject-definitions-and-retention-analysis`) alternative to this
