# Admit production assets only when continuity needs them

Method · `method:admit-production-assets-only-when-continuity-needs-them`

Register a character, place or prop as a reusable generation asset only if it is visibly on screen, must stay consistent across shots, and is not already covered by another asset.

- Source: https://github.com/saturndec/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/src/lib/creative-skills/skills/asset-development/SKILL.md
- First published 2026-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/waooAI/waoowaoo)
- Also called: asset list, character sheet, continuity, reference assets
- 'character sheet' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`, `repo:ukr8b3g-cmyk/h3-character-sheet-designer`, `method:build-a-visual-novel-character-set-in-staged-comfyui-workflows`

## When to use

Planning which reference images to generate before a multi-shot film.

## Decide

Apply three gates; return no assets when none pass; split locations only when their visual structure differs and carries action.

## Inputs

Source script, creative direction, references.

## Method

Screen each entity against the gates, design stable visible appearance for those that pass, write one final image prompt and explicit parameters per asset, and send the biggest-impact designs to the alignment checkpoint.

## Expected artifact

A frozen asset batch with one prompt per asset.

## Check

Every asset appears in a shot with action and is referenced by more than one shot.

## Failure clue

Assets for entities only mentioned in dialogue; camera or lighting changes treated as new assets.

## Provenance

saturndec/waoowaoo creative-skills/asset-development/SKILL.md

## Links

- part of [waoowaoo](../repo/saturndec--waoowaoo.md) (`repo:saturndec/waoowaoo`): method:admit-production-assets-only-when-continuity-needs-them provenance names 'saturndec waoowaoo'
