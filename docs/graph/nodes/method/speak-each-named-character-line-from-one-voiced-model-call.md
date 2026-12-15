# Speak each named character line from one voiced model call

Method · `method:speak-each-named-character-line-from-one-voiced-model-call`

Every line a named game character says comes from one model call made in that person's voice sheet, then gets edited; all player text is checked against a fixed humanizer prompt.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/writing/character-lines.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: de-slop writing, dialogue voice, humanizer

## When to use

Agents write dialogue and UI copy that drifts into generic generated prose.

## Decide

One call per speaker in their own voice; review new player text against a verbatim CC0 humanizer, strictly in plain copy and in spirit in fiction.

## Inputs

Voice sheets per speaker, the humanizer prompt, the quest or UI context.

## Method

Write or update the speaker's voice sheet; generate the line in one call in that voice; edit; run the humanizer pass (cut announcing intros, inflated words, manufactured significance).

## Expected artifact

Dialogue and copy files with lines attributed to speakers.

## Check

Reviewer checks lines against the voice sheet and humanizer rules.

## Failure clue

Lines mixing voices; stock phrases the humanizer lists.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/writing/character-lines.md ; factory/prompts/humanizer.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:speak-each-named-character-line-from-one-voiced-model-call provenance names 'roam game org road machiners'
