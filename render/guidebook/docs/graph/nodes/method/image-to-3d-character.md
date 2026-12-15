# Approved image to multiview reference, textured master and rigged game character

Method · `method:image-to-3d-character`

Lock the character design, build a consistent multiview reference, generate a textured master, rig with a humanoid preset and verified idle, map onto an existing skeleton if needed, and reduce to a game file keeping head and hands detailed.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/image-to-3d-character/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: T-pose and top view character pipeline, auto rig, image to 3d character, multiview reference, 正面T字加俯视图生成绑定角色
- 'auto rig' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`, `method:route-and-gate-auto-rigging-by-subject-class`, `repo:jasongzy/make-it-animatable`, `repo:yfde/anymate`

## When to use

An approved character image must become an animated game character.

## Decide

Keep approved image, master, rig export and game file as separate revisions.

## Inputs

Approved character image.

## Method

Fix role and two thumbnail-readable decisions; make multiview reference; generate master; choose humanoid rig and idle preset; export skinned GLB; check weights and clip; retarget to the game skeleton checking left and right; reduce triangles with head and hand weighting. To rig hands, give the mesh model a front T-pose and a top view with fingers spread.

## Expected artifact

A rigged optimised GLB with idle.

## Check

Weighted joints and an actually playing clip; anatomical left/right correct after retarget; close-up and full-body turn.

## Failure clue

Mirrored limbs after retarget, clip present but static.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/image-to-3d-character/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:image-to-3d-character provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/image-to-3d-character/SKILL.md names 'three'
