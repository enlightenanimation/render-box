# Sculpt a reference image into procedural Three.js pass by pass

Method · `method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass`

Rebuild the object in a photo as code-only Three.js: analyse the image, search a local spec corpus, write a quality contract and detail inventory, then build blockout to structure to form to material to lighting passes, each unlocked only by a screenshot review against the reference.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.agents/skills/img2threejs/SKILL.md
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: image to three.js, img2threejs, procedural reconstruction from photo, sculpt spec
- 'image to three js' also names, in rank order: `method:reconstruct-a-reference-image-as-a-primitive-only-threejs-scene`
- 'img2threejs' also names, in rank order: `repo:img2threejs/img2threejs`, `repo:img2threejs/img2threejs-showcase`, `method:rebuild-a-reference-image-object-as-code-built-threejs-mesh`

## When to use

A user gives an object or character image and wants a procedural Three.js model or sculpt spec.

## Decide

Never one-shot a mesh; a driver script reports the unlocked pass and its unmet criteria; patterned finishes use a projected reference crop rather than a procedural material; say what a single view cannot show.

## Inputs

One reference image, intended use (prop, hero render, rig), optional class record for a known item family.

## Method

Analyse macro to micro parts, materials and identity features; probe the image; run local BM25 spec search into the assessment; write a pre-spec assessment with complexity tier and a detail inventory with a minimum detail count; write the sculpt spec (component tree, pivots, sockets, materials); generate the factory and build pass by pass; after each pass capture a render, make a comparison sheet, score it and fail the pass if an identity feature is wrong; report exactly what changed and what still does not match.

## Expected artifact

assessment.json, sculpt spec, a Three.js factory module, per-pass comparison sheets and review log.

## Check

Each pass clears its acceptance criteria in the driver; identity features verified in a three-quarter view, not only the 2D gate.

## Failure clue

2D gate passes but a three-quarter render reads flat or toy-like; claims of done for features only improved.

## Provenance

jangtrinh/design-os-3d-blender .agents/skills/img2threejs/SKILL.md (img2threejs v1.5, Apache-2.0), forge/next.py, grimoire/

## Links

- alternative to [Reconstruct a reference image as a primitive-only three.js scene](reconstruct-a-reference-image-as-a-primitive-only-threejs-scene.md) (`method:reconstruct-a-reference-image-as-a-primitive-only-threejs-scene`): adds a pass-gated pipeline script, spec retrieval, detail inventory and a deterministic render evaluator
- implements [img2threejs-showcase](../repo/img2threejs--img2threejs-showcase.md) (`repo:img2threejs/img2threejs-showcase`): method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass provenance names 'img2threejs'
- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass provenance names 'jangtrinh design os 3d blender'
- uses [three](../tool/three.md) (`tool:three`): method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass summary names 'three'

## Linked from

- [img2threejs](../repo/img2threejs--img2threejs.md) (`repo:img2threejs/img2threejs`) cites this
- [Divine Eye: deterministic render-to-reference ensemble](../verifier/divine-eye-render-to-reference-ensemble.md) (`verifier:divine-eye-render-to-reference-ensemble`) verifies this
