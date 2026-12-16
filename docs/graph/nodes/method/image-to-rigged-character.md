# Choose an image-to-3D route and rig to idle, walk and run in three.js

Method · `method:image-to-rigged-character`

Pick the route by need (most detail, clean quads, or API automation), generate from clean front and back views, auto-rig with a standard skeleton, export preset clips in place, fix known file issues and play them with AnimationMixer.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/image-to-rigged-character/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: Mixamo skeleton, image to rigged model

## When to use

A front (and back) character view must become an animated three.js model.

## Decide

Detail route for hero assets, retopology route for clean quads, API route when an agent works alone.

## Inputs

Clean A-pose front and back views on flat light.

## Method

Prepare views; generate; optionally retopologise; auto-rig; add idle, walk, run in place; verify clip count before export; locate the actual exported file; fix material misreads on face and hair; load in a viewer with a mixer.

## Expected artifact

A rigged GLB with three clips and a viewer.

## Check

Clip count in export, clips play in place, face maps not misread as relief or metal.

## Failure clue

A preset silently not applied, hair shaded as metal.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/image-to-rigged-character/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:image-to-rigged-character provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:image-to-rigged-character trigger names 'three'
