# Repair a generated model only for listed review defects

Method · `method:repair-a-generated-model-only-for-listed-review-defects`

After independent review lists defects in a generated build, a local repair turn fixes each with the smallest edits and preserves unmentioned parts; truncated builds continue by re-probing current state, not memory.

- Source: https://github.com/physicalvision/artisan/blob/92b00324a8e1362d09d0ffeb90be26ea30479696/pipeline/agents/prompts/coding/repair.user.md
- First published 2026-10-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/physicalvision/artisan)
- Also called: continuation prompt, design coding review agents, local repair, review issues

## When to use

A design, coding and review agent pipeline produces an almost-accepted 3D asset program.

## Decide

Repair is not redesign: no refactors, no unlisted enhancements; the blueprint stays binding.

## Inputs

Blueprint, current model program, structured review issues, tool probes.

## Method

Hand the coder the reviewer's issues as authoritative defects. Require each to be resolved and the model recompiled, leaving all other parts, joints and proportions as they are. When a turn budget ends mid-build, continue the same build: re-run probes and renders to read the current program before editing. Gate the reviewer's submission on a list of missing evidence items.

## Expected artifact

A repaired model program passing the reviewer's checks.

## Check

Reviewer reruns its own tests and confirms each issue fixed without regressions.

## Failure clue

Unrelated parts change after repair, or the coder edits from a stale memory of the file.

## Provenance

physicalvision/artisan pipeline/agents/prompts/{coding,review,design}

## Links

- part of [Artisan](../repo/physicalvision--artisan.md) (`repo:physicalvision/artisan`): method:repair-a-generated-model-only-for-listed-review-defects provenance names 'physicalvision artisan'
