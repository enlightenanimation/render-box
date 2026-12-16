# Rig and animate a procedural bird in three.js

Method · `method:animate-procedural-birds`

Choose species and scale, put the origin between the feet, build wings from overlapping feather tracts that fold, move head and tail independently, ground the toes and fit a tight shadow camera for close shots.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/animate-procedural-birds/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: bird animation, procedural bird, wing fold

## When to use

Perching, takeoff, flight or landing birds in a wildlife scene.

## Decide

Change body, bill, feet and timing together when switching species; test the silhouette against light and dark backgrounds.

## Inputs

Species references, world scale, perch geometry.

## Method

Group breast, neck, head, shoulders, tail around a foot origin; hinge the lower bill; build two feather tracts per wing; animate fold, head and tail independently; plant toes on the perch; fit a small directional shadow camera including the perch.

## Expected artifact

An animated bird rig.

## Check

Close-up shot: silhouette identifies the species, toes stay planted, shadow matches feather pose.

## Failure clue

Generic bird silhouette, sliding feet, shadow from the wrong pose.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/animate-procedural-birds/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:animate-procedural-birds provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/animate-procedural-birds/demo/index.html names 'three'
