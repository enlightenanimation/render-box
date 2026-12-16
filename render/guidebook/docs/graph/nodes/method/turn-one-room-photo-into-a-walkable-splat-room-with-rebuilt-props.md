# Turn one room photo into a walkable splat room with rebuilt props

Method · `method:turn-one-room-photo-into-a-walkable-splat-room-with-rebuilt-props`

List a photo's movable objects, erase them for a clean plate, cut each out on white, build a splat world from the plate and 3D models from the cut-outs, add impact sounds, then level, scale and lens-fit the world and place the objects back with physics.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-walkable-room/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: image to splat world with props, image-blaster pipeline, photo to walkable room

## When to use

One interior photo should become a browser scene a visitor can walk into and play with.

## Decide

Pick two or three movable objects per room; everything else stays in the splat.

## Inputs

One interior photo; optional restyle.

## Method

Describe the photo and list objects with boxes, support surfaces, sizes and materials; one removal-only edit for the plate; one cut-out edit per object; single-image world model on the plate; image-to-3D on each cut-out; short impact one-shots per object; level and scale the world from its own splats, fit its lens, derive a collision heightfield, place objects where the photo had them, and serve with a splat renderer and physics.

## Expected artifact

A browser scene with a splat world and interactive 3D props.

## Check

Rendered view from the photo camera overlays the original photo; objects sit on their surfaces at plausible scale.

## Failure clue

Plate edit removed or altered more than the listed objects, so the world has holes or ghosts.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-walkable-room/SKILL.md

## Links

- implements [image-blaster](../repo/neilsonnn--image-blaster.md) (`repo:neilsonnn/image-blaster`): read in scenario-labs/skills at 65cdc363ac00: skills/scenario-walkable-room/SKILL.md names 'neilsonnn image blaster'
- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:turn-one-room-photo-into-a-walkable-splat-room-with-rebuilt-props provenance names 'scenario labs skills'
