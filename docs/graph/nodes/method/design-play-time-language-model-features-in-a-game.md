# Design play-time language-model features in a game

Method · `method:design-play-time-language-model-features-in-a-game`

Patterns for a running game that calls a language model: NPCs answering in their own words, AI opponents or teammates that plan, a narrator or game master, a judge of typed input, per-save quests, with text or JSON output.

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/src/plugins/genex/skills/genex-llm-in-games/SKILL.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: ai game master, llm in games, llm npc

## When to use

A game design wants model-driven characters or content at play time.

## Decide

Use JSON output for anything the game logic reads; keep model calls off the frame loop; never embed an author key in the client.

## Inputs

Game design, the platform's model call API.

## Method

Pick the role (NPC, opponent, narrator, judge, quest writer); define the structured output; call asynchronously with timeouts and fallbacks; keep game rules in code and let the model choose among legal moves; surface cost/approval to the player.

## Expected artifact

Game code with bounded model calls and fallbacks.

## Check

Game stays playable when the call fails or is declined; parsed JSON validated before use.

## Failure clue

Model output trusted as game state; calls blocking rendering.

## Provenance

genex-games/genex-desktop src/plugins/genex/skills/genex-llm-in-games/SKILL.md, genex-tool-llm, genex-recommendations/play-time-models

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:design-play-time-language-model-features-in-a-game provenance names 'genex games genex desktop'
