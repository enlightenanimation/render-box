# Make a painted head follow the cursor with a pose grid

Method · `method:build-a-cursor-following-head-from-a-pose-grid`

Generate head-turn extremes with an image editor, in-between clips with a start/end-frame video model, assemble a yaw by pitch grid on one fixed body plate, and play it with a spring.

- Source: https://github.com/Moh4696/open-3d-skills/blob/abb53d2322de84e18c644c4fb43bbddd2cb6ca7e/skills/cursor-rig/SKILL.md
- Also called: eyes follow mouse, look at cursor, pose grid

## When to use

A hero illustration should look at the visitor without 3D modelling or face tracking.

## Decide

Keep the painting; 19 yaw steps by 8 pitch rows reads as continuous.

## Inputs

upscaled forward-facing plate, image-edit and image-to-video models

## Method

Upscale the plate; edit to eight head extremes pinning everything but the head; generate turn clips between keyframes; select frames by measured head position, align and mask onto the one body plate, fill gaps with optical-flow in-betweens; play with a spring-driven canvas player that blinks and idles.

## Expected artifact

pose strips, plate image, rig.json, canvas player

## Check

Head turns smoothly with no body or lighting drift across poses.

## Failure clue

Outpainting re-rendering the face; body pixels changing between poses.

## Provenance

https://github.com/Moh4696/open-3d-skills@abb53d2322de skills/cursor-rig/SKILL.md

## Links

- alternative to [Dress one fixed base body to build a consistent character sprite set](dress-a-fixed-base-body-for-a-sprite-set.md) (`method:dress-a-fixed-base-body-for-a-sprite-set`): both pin one base image and vary only the moving part
- part of [Open 3D Skills](../repo/moh4696--open-3d-skills.md) (`repo:moh4696/open-3d-skills`)
