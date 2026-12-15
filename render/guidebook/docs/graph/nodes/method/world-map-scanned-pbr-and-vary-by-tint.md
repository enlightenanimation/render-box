# World-map scanned PBR and vary it by tint

Method · `method:world-map-scanned-pbr-and-vary-by-tint`

Apply scanned CC0 PBR sets with world-space planar mapping in metres per repeat, share texture objects, and vary one set across buildings with grey tints and scales instead of more textures.

- Source: https://github.com/meshy-dev/threert/blob/127d7a4ab563bf6ea71d372011845701d70b9604/.claude/skills/threert-scene-authoring/references/materials.md
- First published 2026-11-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/meshy-dev/ThreeRT)
- Also called: PBR tint variation, Poly Haven textures, world mapping textures

## When to use

Many buildings or surfaces need believable variety on a texture-memory budget.

## Decide

World mapping where UVs are poor; tints and scale for variety; 1k maps except a hero ground.

## Inputs

Scanned diffuse, OpenGL normal and roughness maps.

## Method

Load maps with correct colour spaces; set worldScale in metres; tint 0.55-0.85 grey slightly warm or cool per building; add grime and puddle maps through the material library; cache textures by URI.

## Expected artifact

Varied facades and ground from a few texture sets.

## Check

Close-up renders of facade and ground show no stretching or obvious repeats.

## Failure clue

Wrong normal convention (DirectX vs OpenGL); diamond-tread metal used as ground; texture memory blowout.

## Provenance

github.com/meshy-dev/threert .claude/skills/threert-scene-authoring/references/materials.md, assets.md

## Links

- part of [ThreeRT](../repo/meshy-dev--threert.md) (`repo:meshy-dev/threert`): method:world-map-scanned-pbr-and-vary-by-tint provenance names 'meshy dev threert'
- uses [Poly Haven](../project/polyhaven.md) (`project:polyhaven`): read in meshy-dev/threert at 127d7a4ab563: .claude/skills/threert-scene-authoring/references/assets.md names 'poly haven'
