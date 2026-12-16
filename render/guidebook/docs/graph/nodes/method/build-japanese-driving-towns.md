# Lay out a driveable town readable from the car

Method · `method:build-japanese-driving-towns`

Start with a route describable after one lap, place districts with landmark silhouettes at driving distance and material detail at curb distance, and place frontage along a densely sampled centreline by distance.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-japanese-driving-towns/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: city blockout, driving town, street layout

## When to use

Laying out a town for a driving game, or streets that read empty from the car.

## Decide

Silhouette for the approach, surface detail for close passes; local industry and transit give identity.

## Inputs

Route centreline in metres, district list.

## Method

Plan the lap; define per-district silhouettes and close detail; sample the centreline densely; place frontage by distance; add a climb to a destination.

## Expected artifact

A driveable town.

## Check

Drive the lap: every district identifiable; frontage aligned with the road.

## Failure clue

Repetitive empty frontage, landmarks hidden from the road.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-japanese-driving-towns/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-japanese-driving-towns provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-japanese-driving-towns/SKILL.md names 'three'
