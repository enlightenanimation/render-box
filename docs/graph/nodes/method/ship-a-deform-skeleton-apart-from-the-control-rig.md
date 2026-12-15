# Ship a deform skeleton apart from the control rig

Method · `method:ship-a-deform-skeleton-apart-from-the-control-rig`

Keep animator controls and constraints in a control rig and export only a deformation skeleton with evaluated motion, sockets at real pivots, shared rig families, and an extreme-pose sheet before export.

- Source: https://github.com/majidmanzarpour/blender-game-skills/blob/f5a1a73aad4a75911185df76dcafd60b1a506c6d/README.md
- First published 2026-09-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/majidmanzarpour/blender-game-skills)
- Also called: deform bones, game rigging, sockets

## When to use

Rigging a character, creature, vehicle or hinged prop for a game engine.

## Decide

One rig family per asset; DEF- bones only in delivery; no negative scale; stable rest pose recorded in the manifest.

## Inputs

LOW meshes, the rig family, socket roles, an animation list.

## Method

Build RIG_CTRL and RIG_DEF separately; bind with at most four influences; render an extreme-pose sheet; place wheel and hinge bones at axles and hinge lines; export evaluated deformation with an animation event contract.

## Expected artifact

A delivery skeleton, sockets, clip list and animation-contract.json.

## Check

Pose sheet shows no candy-wrapper or collapse; round trip lists the same bones and clip lengths.

## Failure clue

Engines receiving Blender constraints they cannot evaluate; numbered bone names breaking retargeting.

## Provenance

https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/references/rigging-animation.md)

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`): method:ship-a-deform-skeleton-apart-from-the-control-rig provenance names 'majidmanzarpour blender game skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:ship-a-deform-skeleton-apart-from-the-control-rig failure_clue names 'blender'
