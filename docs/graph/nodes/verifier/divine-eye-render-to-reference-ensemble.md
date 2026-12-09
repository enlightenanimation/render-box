# Divine Eye: deterministic render-to-reference ensemble

Verifier · `verifier:divine-eye-render-to-reference-ensemble`

A zero-token pixel evaluator comparing a render with its reference: hard gates on silhouette IoU (below 0.85) and scale delta (above 0.08), soft signals for proportion, symmetry, perceptual hash, colour and a gradient-orientation objectness descriptor robust to background and brightness.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.claude/skills/img2threejs/forge/stage4_review/divine_eye.py
- Also called: divine eye, objectness hog descriptor, render reference similarity, silhouette iou gate

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): verifier:divine-eye-render-to-reference-ensemble locator names 'jangtrinh design os 3d blender'
- verifies [Sculpt a reference image into procedural Three.js pass by pass](../method/sculpt-a-reference-image-into-procedural-threejs-pass-by-pass.md) (`method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass`): verifier:divine-eye-render-to-reference-ensemble locator names 'img2threejs'

## Linked from

- [Subordinate a VLM judge to deterministic hard gates](../method/subordinate-a-vlm-judge-to-deterministic-hard-gates.md) (`method:subordinate-a-vlm-judge-to-deterministic-hard-gates`) uses this
