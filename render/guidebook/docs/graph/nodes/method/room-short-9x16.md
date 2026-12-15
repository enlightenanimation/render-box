# Make a 9:16 short set in the creator's 3D room

Method · `method:room-short-9x16`

Put roughly 60% product demo on the creator's real devices rendered in Blender on a rented GPU and 40% the creator on camera generated from approved stills, checked against a written brief.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/room-short-9x16/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: blender device screens, room short

## When to use

A short should feel like sitting in the creator's room watching the demo.

## Decide

Demo must be clearly visible and never clipped; the face is never graded, covered or under type.

## Inputs

3D room scene, demo captures, approved stills, the parent short skill's pipeline.

## Method

Render device screens with the demo in Blender (drafts then finals); generate camera clips from approved stills; compose to the voice; run the export checks; judge against the brief.

## Expected artifact

A ~60 s 9:16 room short.

## Check

Every cut checked against the brief list; export spec check.

## Failure clue

Clipped designs; face under captions.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/room-short-9x16/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:room-short-9x16 provenance names 'mengto skills'
- requires [blender](../tool/blender.md) (`tool:blender`): method:room-short-9x16 method names 'blender'
- uses [Seedance (ByteDance video model)](../model/seedance.md) (`model:seedance`): read in mengto/skills at 6f5ed48224e2: agent-skills/video-editing/room-short-9x16/references/prompts.md names 'seedance 2 5'
