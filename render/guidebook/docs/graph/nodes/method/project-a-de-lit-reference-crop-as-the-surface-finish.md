# Project a de-lit reference crop as the surface finish

Method · `method:project-a-de-lit-reference-crop-as-the-surface-finish`

For a patterned or likeness-critical surface, model the geometry procedurally but take the finish from the photo itself: flatten its lighting, estimate a starting camera, align the mesh silhouette to the photo and project then bake the crop into UV space.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.claude/skills/img2threejs/forge/stage3_build/generate_threejs_factory.py
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: camera projection bake, de-lit albedo, likeness projection, projected texture from photo

## When to use

A procedural material visibly fails to match a patterned finish or a face in the single reference.

## Decide

Projection when matching this one reference matters most; procedural finish only when live view-dependent response matters more.

## Inputs

Reference crop, fitted mesh, a reference camera estimate.

## Method

Approximate albedo by normalising each pixel against a blurred luminance estimate (review against the source, since speculars and deep shadow survive); seed a reference camera from aspect and a default field of view, then refine pose by overlaying mesh renders on the photo until silhouettes align; write a projection descriptor (camera, image, mesh, back and side inference) and run the projective material and UV bake in the runtime.

## Expected artifact

De-lit albedo image, reference camera block, projection descriptor, baked texture.

## Check

Overlay of the projected render on the reference matches silhouettes; inferred back faces flagged.

## Failure clue

Baked shadows or highlights reappear under scene light; projection smears where the camera never saw.

## Provenance

jangtrinh/design-os-3d-blender img2threejs forge/stage1_intake/delight_albedo.py, solve_camera_pose.py, stage3_build/bake_projected_texture.py, grimoire/character/likeness_maximization.md

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:project-a-de-lit-reference-crop-as-the-surface-finish provenance names 'jangtrinh design os 3d blender'
- uses [three](../tool/three.md) (`tool:three`): read in jangtrinh/design-os-3d-blender at 0805b60822e5: .claude/skills/img2threejs/docs/UPGRADE_PLAN.md names 'three'
