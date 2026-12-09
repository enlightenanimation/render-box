# Redraw a game-camera 3D guide into a true-size sprite

Method · `method:redraw-a-game-camera-3d-guide-into-a-true-size-sprite`

Render blocks, a 3D model or a posed mannequin from the game's exact camera at real sprite size, let an image model redraw only the look, then lay the result back on the guide with cutout, shadow and anchor.

- Source: repo:sunghwan0112/spritecast
- Also called: 3D guide, game sprite, isometric sprite, sprite sheet

## When to use

A game needs props or characters at a fixed isometric or top-down angle and size, in a given art style.

## Decide

The geometry, angle and size come from the rendered guide; the image model only restyles. Fix problems in the guide, not by redrawing.

## Inputs

Object or character spec, camera pitch/yaw, sprite size, style reference, optional 3D model or rig.

## Method

Build the guide (blocks, model or rigged mannequin) and render it with the game camera; show the free guide before any paid drawing; send guide plus style to the image model with explicit size and angle words; cut out, fit back onto the guide silhouette, bake shadow and set anchor; for walks, draw sheets per facing from posed guides; export to engine formats.

## Expected artifact

Sprites or sheets at exact pixel size with shadows and anchors, plus engine export files.

## Check

Overlay the drawn sprite on the guide render: silhouette, angle and foot anchor must match; walk frames advance the feet.

## Failure clue

Drawn angle drifts from the camera, sizes vary between frames, a walk that slides, halo after cutout.

## Provenance

repo:sunghwan0112/spritecast skills/spritecast/SKILL.md

## Links

- part of [spritecast](../repo/sunghwan0112--spritecast.md) (`repo:sunghwan0112/spritecast`)
- uses [PNG](../format/png.md) (`format:png`)
- uses [GPT Image](../model/gpt-image.md) (`model:gpt-image`)
- uses [blender](../tool/blender.md) (`tool:blender`)
- uses [godot](../tool/godot.md) (`tool:godot`)
