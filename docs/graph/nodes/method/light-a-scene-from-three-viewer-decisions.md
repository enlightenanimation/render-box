# Light a scene from three viewer decisions

Method · `method:light-a-scene-from-three-viewer-decisions`

Before lighting, write down the subject and its scale at camera distance, the plausible light source, and the surface response that sells it; render a Blender study and publish the same set as an orbitable web page.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/skills/openmotion-game/cinematic-scene-rendering/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: blender to web, cinematic lighting, glb viewer, lookdev
- 'lookdev' also names, in rank order: `method:prove-a-2-5d-look-on-one-prop-and-one-character-before-bulk`

## When to use

A 3D scene looks flat or plastic and needs believable lighting and materials.

## Decide

Decide subject, source and surface response first; choose offline Cycles study or self-contained web scene.

## Inputs

A brief or reference, local GLB models or a .blend.

## Method

Record the three decisions; build the set around the shot; render the Blender study; for the web, export a self-contained GLB without Draco/Meshopt/KTX2 plus the world HDR and build a static page with orbit controls that reuses the camera, target, PBR materials and lights.

## Expected artifact

A Cycles render and a static web folder viewable from any host.

## Check

Compare study render and web page from the saved camera; surfaces read as the intended material.

## Failure clue

Compressed GLB that the page builder cannot load; procedural surfaces losing their pattern in the browser.

## Provenance

nexu-io/opengame skills/openmotion-game/cinematic-scene-rendering/SKILL.md

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:light-a-scene-from-three-viewer-decisions provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- requires [blender](../tool/blender.md) (`tool:blender`): method:light-a-scene-from-three-viewer-decisions method names 'blender'
- requires [three](../tool/three.md) (`tool:three`): method:light-a-scene-from-three-viewer-decisions method names 'three'
