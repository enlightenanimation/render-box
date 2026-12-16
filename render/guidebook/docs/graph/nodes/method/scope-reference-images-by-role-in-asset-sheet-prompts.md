# Scope each reference image by its role in asset sheet prompts

Method · `method:scope-reference-images-by-role-in-asset-sheet-prompts`

An asset image prompt states its purpose (actor, character, scene, prop, costume), fixed display defaults, and for every attached reference exactly what to keep from it and what not to inherit.

- Source: https://github.com/forget-c/jellyfish/blob/f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff/backend/app/services/studio/generation/asset_image/prompt_rules.py
- First published 2026-03-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Forget-C/Jellyfish)
- Also called: character sheet prompt, costume reference, identity reference, prop sheet prompt, reference image roles
- 'costume reference' also names, in rank order: `method:pick-pose-costume-and-face-references-from-a-tagged-catalog`
- 'reference image roles' also names, in rank order: `method:separate-style-identity-and-first-frame-references-for-shot-prompts`

## When to use

Generating reusable design sheets for characters, scenes, props or costumes with several reference images.

## Decide

Bind each reference to one role; an identity reference keeps face and body but not clothes; a costume reference keeps cut and material but not the mannequin.

## Inputs

Subject name and confirmed description, view angle, visual style, references with roles.

## Method

Fill a fixed template: purpose line for the asset type, subject and confirmed traits (do not add identity facts), style and genre, view angle, framing, background and even lighting defaults, only features visible from this view, one instruction line per reference role (identity, costume, prop, layout, style, design), extra display requests only if consistent, exclusions (text, watermarks, extra subjects).

## Expected artifact

A sheet image per asset with references applied only within their roles.

## Check

Face matches identity reference while clothing matches the costume reference; no style-reference subject copied.

## Failure clue

Outfit leaking from an identity photo, style reference composition copied, labels or watermarks drawn in.

## Provenance

forget-c/jellyfish backend/app/services/studio/generation/asset_image/prompt_rules.py, backend/app/core/contracts/asset_prompts.py

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`): method:scope-reference-images-by-role-in-asset-sheet-prompts provenance names 'forget c jellyfish'
