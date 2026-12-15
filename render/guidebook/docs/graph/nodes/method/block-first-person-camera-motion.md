# Block a first-person camera move onto a real prop target

Method · `method:block-first-person-camera-motion`

Store a target point in the prop's local space, transform it to world after the prop pose updates, and animate motivated head turns and push-ins that land precisely; judge from the eye at speed and frame by frame.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/block-first-person-camera-motion/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: first person camera, push-in

## When to use

A virtual first-person camera drifts, floats or loses the action.

## Decide

Aim at a point on the actual prop, not a world constant.

## Inputs

Prop rig, target point in local coordinates, beat timings.

## Method

Define target in prop space; update after prop pose; ease head turns and push-ins; check the target's screen position, edge travel direction and finger margin at the fastest frames.

## Expected artifact

A camera path that keeps the action framed.

## Check

Watch at delivery speed then step through fastest frames; landing holds the target in place.

## Failure clue

Target drifting because it was computed before the prop moved.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/block-first-person-camera-motion/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:block-first-person-camera-motion provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/procedural-film/block-first-person-camera-motion/SKILL.md names 'three'
