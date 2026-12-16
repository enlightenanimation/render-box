# Choose generated asset sources by type and budget

Method · `method:choose-generated-asset-sources-by-type-and-budget`

Route each asset type to a source (paid image model for on-screen art, local image-to-GLB and rigging for 3D, local audio models for sound and voice, paid APIs for music and acting) and let budget words decide.

- Source: https://github.com/htdt/godogen/blob/07eaa1d11e82dc15bfdee1fcda994ec09cb6d965/CHANGELOG.md
- First published 2026-02-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/htdt/godogen)
- Also called: asset generation, image to glb, sprite generation
- 'sprite generation' also names, in rank order: `method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer`, `method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair`, `method:codex-gpt-image-2-5-flare`

## When to use

A game or video needs generated images, sprites, 3D, rigs or audio.

## Decide

Local first for 3D and audio; propose paid images with a whole-set estimate before the first paid call; fall back to paid APIs when local tools are absent.

## Inputs

The asset list, budget wording, installed local generators, API keys.

## Method

Detect local tools on PATH; classify each asset; estimate cost; confirm; generate in batches; place outputs in the project.

## Expected artifact

Sprites, GLBs, rigged humanoids, sound effects and voice lines.

## Check

Assets load in the engine and match the reference images.

## Failure clue

Paid calls made without an estimate; local placeholders used for hero art.

## Provenance

https://github.com/htdt/godogen (skills/asset-gen/SKILL.md)

## Links

- part of [godogen](../repo/htdt--godogen.md) (`repo:htdt/godogen`): method:choose-generated-asset-sources-by-type-and-budget provenance names 'htdt godogen'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:choose-generated-asset-sources-by-type-and-budget summary names 'glb'
