# Caption the final edit in one house style

Method · `method:caption-the-final-edit-in-one-house-style`

Caption only after the cut, timed to the words the edit actually plays, choose one look (saved house style first, then the named look, else by genre and picture), fix misheard names in the same pass and keep text in the safe zone.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/add-captions/SKILL.md
- First published 2026-08-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/iterative-computer/powermove)
- Also called: burned captions, captions after edit, subtitle style

## When to use

A finished or nearly finished edit needs on-screen captions.

## Decide

Saved house style beats a named look beats a genre default (social/vertical: pop or spotlight; film/doc: cinematic or classic; busy picture: boxed). One look per video.

## Inputs

Edit with word timing; optional style; list of names and terms likely misheard.

## Method

Generate captions from the edit (not the source) so removed words never appear; pass a replace map for names, products and numbers spelled one way throughout; keep lines short inside the safe zone; save a look the person wants reused.

## Expected artifact

Caption layer synced to the played words in one consistent look.

## Check

Spot-check caption timing at several joins; grep caption text for each name variant; check bounds against the platform safe zone.

## Failure clue

Captions show cut words or drift after a join because they were made before the cut.

## Provenance

https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/add-captions/SKILL.md

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`): method:caption-the-final-edit-in-one-house-style provenance names 'iterative computer powermove'
