# Ground game outcomes in sourced domain rules

Method · `method:ground-game-outcomes-in-sourced-domain-rules`

For a learning or simulation game, source the real rules of the domain, map each to a player decision and its consequence, implement them in one shared simulation and test that simulation against the sourced cases.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/skills/ga-domain/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: domain rules game, game anything, knowledge to mechanic, learn by playing, serious game
- 'game anything' also names, in rank order: `repo:hkuds/game-anything`

## When to use

A game must teach or model a real activity, so its outcomes must follow how the domain actually behaves.

## Decide

Start from an activity people already do; turn each sourced rule into a mechanic row (knowledge, decision, consequence); keep authored knobs separate from domain constants.

## Inputs

Topic, sources for rules, chosen genre template, knowledge goal.

## Method

Write a knowledge-to-mechanic table citing sources. Implement rules in the shared rules module, compiled from data where possible. Add tests that replay a sourced case and require the documented outcome. Record domain and declared claims in the package manifest. Before changing any transition that uses a rule, re-check its source.

## Expected artifact

Rules module plus tests and a cited knowledge map.

## Check

Sourced-case tests pass; an independent review checks the knowledge tags against play.

## Failure clue

A mechanic that rewards a move the domain would punish; tuning knobs changed in place of a sourced constant.

## Provenance

HKUDS/Game-Anything harness/skills/ga-domain/SKILL.md, ga-game-design/SKILL.md, game-anything/SKILL.md

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:ground-game-outcomes-in-sourced-domain-rules provenance names 'hkuds game anything'
