# Compose multi-character turn prompts from persona cards

Method · `method:compose-multi-character-turn-prompts-from-persona-cards`

Build each character's turn prompt from its card (persona, speaking style, relationship, stance), the others on stage and their positions, topic, memories and events, with strict reply rules, and keep the built prompts as golden fixtures.

- Source: https://github.com/livliv-dev/stage/blob/af910bff32bc244a8976ca5f70242cfe3b1a50d7/stage/src/brain.ts
- First published 2026-11-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/livliv-dev/vtuber-stage)
- Also called: co-host, multi-character dialogue, persona card, vtuber prompt

## When to use

Several AI characters talk together live or in a video.

## Decide

One short line per turn that first picks up the previous speaker; never claim to be human when sincerely asked.

## Inputs

Cards, roster with left-to-right positions, topic, history, memories, event, language.

## Method

Assemble identity, honesty rule, persona and style examples (tone only), co-present characters and positions, role (host/guest), topic, reply limits; for realtime voice add tool-call rules for stage reactions; snapshot prompts as fixtures.

## Expected artifact

Prompt files and trace fixtures.

## Check

Fixture diff unchanged unless intended; replies stay within length.

## Failure clue

Characters answering in turn like a quiz, copying the style examples verbatim.

## Provenance

github.com/livliv-dev/stage stage/test/prompts

## Links

- part of [LivLiv Stage](../repo/livliv-dev--stage.md) (`repo:livliv-dev/stage`): method:compose-multi-character-turn-prompts-from-persona-cards summary names 'stage'
