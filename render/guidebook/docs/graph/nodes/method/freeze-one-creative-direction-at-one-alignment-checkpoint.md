# Freeze one creative direction at one alignment checkpoint

Method · `method:freeze-one-creative-direction-at-one-alignment-checkpoint`

Turn intent and source facts into one project-wide presentation policy across visual, narrative, directing, editing, sound and assets, asking the user only about the one or two biggest choices.

- Source: https://github.com/saturndec/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/src/lib/creative-skills/skills/creative-direction/SKILL.md
- First published 2026-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/waooAI/waoowaoo)
- Also called: alignment checkpoint, creative direction, look lock
- 'creative direction' also names, in rank order: `skill:render-box-planning`, `method:direct-an-original-brand-identity-from-a-business-brief`, `method:iterate-visual-design-on-named-candidates-from-inspected-references`

## When to use

After the script and before any asset generation.

## Decide

Return one final direction, not candidates; ask about at most the two decisions with the largest style space.

## Inputs

Source text, references, distribution goal.

## Method

Compare options internally, converge on one, fill each executable field, keep the user's raw style words as context only, pause once for the core presentation freeze.

## Expected artifact

One direction document every later step reads.

## Check

All fields filled; one checkpoint question at most two items.

## Failure clue

Mood-board labels without executable rules; asking per asset.

## Provenance

saturndec/waoowaoo creative-skills/creative-direction/SKILL.md

## Links

- part of [waoowaoo](../repo/saturndec--waoowaoo.md) (`repo:saturndec/waoowaoo`): method:freeze-one-creative-direction-at-one-alignment-checkpoint provenance names 'saturndec waoowaoo'
