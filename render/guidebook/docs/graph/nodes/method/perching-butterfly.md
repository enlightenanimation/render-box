# Perching butterfly that lands on a real plant surface

Method · `method:perching-butterfly`

Hinge four wings at the thorax with mirrored axes and lagged hindwings, store the perch in plant-local coordinates offset along the surface normal, bring feet to the anchor on landing and take off when disturbed.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/perching-butterfly/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: butterfly animation, perch landing

## When to use

A small 3D insect must fly, bank, land on a plant and take off.

## Decide

Compute the perch from an upward surface sample in the plant frame, updated after plant transforms.

## Inputs

Butterfly mesh parts, plant mesh.

## Method

Parent thorax and wings to a body group; place pivots at the thorax; lag hindwings; sample an upward face for the perch; offset along normal; bank on approach; settle feet to the anchor with a readable dorsal angle; blend to takeoff on disturbance.

## Expected artifact

An animated butterfly with landing behaviour.

## Check

Force a landing and orbit past side view: no floating feet, backwards approach, crossed hinges or takeoff penetration.

## Failure clue

Feet floating above moss, wings passing through each other.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/perching-butterfly/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:perching-butterfly provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/perching-butterfly/demo/index.html names 'three'
