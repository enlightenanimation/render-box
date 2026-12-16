# Parallax the iris under a refractive cornea

Method · `method:parallax-the-iris-under-a-refractive-cornea`

Make avatar eyes read as deep by offsetting iris texture lookups along the view ray refracted through a cornea, darkening a limbal ring, and adding lid occlusion that follows blinks.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/891-realism-05-eye-shading.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: eye shader, iris parallax, limbal ring

## When to use

Real-time avatars whose painted eyes look flat.

## Decide

Shade only eye materials; leave avatars without eye meshes untouched.

## Inputs

Eye mesh, base-colour texture, blink morph weight.

## Method

Find iris centre and radius in UV space from the radial colour profile once per texture (table for known templates); in the eye shader refract the view ray with cornea IOR about 1.376 and shift iris UVs by an iris depth of about 2.5 mm; darken a band at the iris edge; keep a sharp clearcoat highlight; darken the upper eyeball by vertical UV scaled by blink; inject with onBeforeCompile and a cache key.

## Expected artifact

Eye material with depth that holds at oblique angles.

## Check

Render the same avatar at three angles with the effect on and off; iris should shift relative to the cornea highlight.

## Failure clue

Iris slides off the eyeball or other materials change because the shader hook was not scoped.

## Provenance

repo:nirholas/three.ws prompts/archive/891-realism-05-eye-shading.md; docs/realism/

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:parallax-the-iris-under-a-refractive-cornea provenance names 'nirholas three ws'
- uses [three](../tool/three.md) (`tool:three`): method:parallax-the-iris-under-a-refractive-cornea check names 'three'
