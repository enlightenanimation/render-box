# Texture a level by projecting painted views from player cameras

Method · `method:texture-a-level-by-projecting-painted-views-from-player-cameras`

Paint from cameras a player could stand at, under flat overcast light, rather than texturing each object.

- Source: https://github.com/patch-gg/trompe/blob/ba9ef76687f57eef157057c7592d26e59c805992/README.md
- Status: proposed
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/patch-gg/trompe)
- Also called: texture a level by projecting painted views from player cameras

## When to use

A UV-mapped level or set needs one coherent texture from a text description of its materials.

## Decide

Paint from cameras a player could stand at, under flat overcast light, rather than texturing each object.

## Inputs

GLB with UVs; material description; image model.

## Method

Place cameras at plausible player positions covering the surfaces; paint each view with the image model under overcast light; project every painting back onto the mesh; blend overlaps by view angle; bake into one texture.

## Expected artifact

One baked texture atlas for the GLB, without baked-in shadows.

## Check

Render the level from a camera not used for painting; look for seams, stretched texels and painted shadows that fight engine lighting.

## Failure clue

Smears on surfaces seen at grazing angles, or doubled shadows once engine lights are added.

## Provenance

repo:patch-gg/trompe; saved reference

## Linked from

- [trompe](../repo/patch-gg--trompe.md) (`repo:patch-gg/trompe`) implements this
