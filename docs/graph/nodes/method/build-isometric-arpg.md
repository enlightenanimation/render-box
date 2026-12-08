# Build one complete isometric ARPG loop before expanding

Method · `method:build-isometric-arpg`

Inspect entry, loop, content model, controls, saves and tests; record a baseline; build menu, character choice, movement, one encounter, reward, progression and continuation; verify with tests, build and a real playthrough.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-isometric-arpg/SKILL.md
- Also called: game loop, isometric rpg, vertical slice

## When to use

Starting or extending a web isometric action RPG.

## Decide

One coherent playable loop before more content.

## Inputs

Existing repo, content data, save model.

## Method

Inspect architecture; preserve unmerged work; implement the loop pieces; connect saves; test.

## Expected artifact

A playable vertical slice.

## Check

Unit tests, type and lint checks, production build, browser playthrough of fresh start and saved continuation.

## Failure clue

Features without a closed loop, building on a stale branch.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-isometric-arpg/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [three](../tool/three.md) (`tool:three`)
