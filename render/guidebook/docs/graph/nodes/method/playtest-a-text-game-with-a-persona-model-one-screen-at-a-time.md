# Playtest a text game with a persona model, one screen at a time

Method · `method:playtest-a-text-game-with-a-persona-model-one-screen-at-a-time`

Give a model a short player persona and no other knowledge, show the game one screen at a time ending in numbered choices, and have it pick a number and say what it thinks on each screen.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/writing/playtest-prompt.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: llm player, persona playtest, text rpg playtest

## When to use

Checking whether text-heavy game writing reads well to a first-time player, including in another language.

## Decide

Persona per audience and language; the model may not read files or run commands.

## Inputs

Persona situation, screen renderer.

## Method

Send the persona prompt; render a screen; take the chosen number and comment; advance; collect comments on confusing or flat text.

## Expected artifact

A transcript of choices and reactions per screen.

## Check

Reactions point to specific screens and lines.

## Failure clue

The model breaks persona or games the choices.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/writing/playtest-prompt.md; https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/docs/writing/playtest-prompt-ru.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:playtest-a-text-game-with-a-persona-model-one-screen-at-a-time provenance names 'roam game org road machiners'
