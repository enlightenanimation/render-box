# Rebuild a photo as readable Blender code

Method · `method:rebuild-a-photo-as-readable-blender-code`

Have an agent write a Blender script that reproduces a photo's scene, then compare renders with the photo before rendering new views.

- Also called: inverse graphics by code, unrender

## When to use

New camera views of a photographed scene are needed and the result must stay editable.

## Decide

Write the scene as code (primitives, materials, lights, camera) instead of running a reconstruction or world model.

## Inputs

One photo, Blender, a camera guess.

## Method

Agent drafts a bpy script; render from the matched camera; compare with the photo side by side; edit geometry, materials and light; then move the camera for new views.

## Expected artifact

A readable .py scene script, matched render, new-view renders.

## Check

Matched-camera render overlaid on the photo (op:measure.visual or a side-by-side sheet) shows aligned layout and similar lighting.

## Failure clue

New views reveal missing back sides or flat cards, since only the photographed side was modelled.

## Provenance

post:2129598778407551175; github.com/chingswy/unrender

## Links

- part of [unrender](../repo/chingswy--unrender.md) (`repo:chingswy/unrender`)

## Linked from

- [Generate an orthographic view sheet first, then each view alone at full resolution](generate-an-orthographic-view-sheet-then-full-resolution-single-views.md) (`method:generate-an-orthographic-view-sheet-then-full-resolution-single-views`) uses this
