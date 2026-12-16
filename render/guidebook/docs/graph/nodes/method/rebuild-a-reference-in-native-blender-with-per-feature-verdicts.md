# Rebuild a reference in native Blender with per-feature verdicts

Method · `method:rebuild-a-reference-in-native-blender-with-per-feature-verdicts`

Reconstruct an object from photos with native Blender geometry only: pin reference bytes, research datasheets, confirm purpose and scope with the owner, then judge every critical feature PASS, FAIL or UNKNOWN with its proof view instead of a global score.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.agents/skills/blender-image-to-3d/SKILL.md
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: fidelity contract, image to 3d blender native, reference reconstruction rubric

## When to use

A reference photo or drawing must become a Blender model without generated or downloaded meshes.

## Decide

Primary view decides count, facing, placement and silhouette; close-ups decide local profile; unseen surfaces stay UNKNOWN; request input when a missing section would change the build.

## Inputs

Reference images (hashed), datasheets for bought parts, owner answers on purpose, scope and motion.

## Method

Pin references with hashes; write an engineering and material breakdown in millimetres; optionally make orthographic, turnaround, exploded and parts sheets as subordinate evidence; ask the owner to confirm purpose, mechanical scope and media contract; build in staged passes; before viewing a candidate, list expected critical features; review primary, close-ups and an opposing view; record PASS/FAIL/UNKNOWN per feature with proof view and falsifier.

## Expected artifact

master contract, spec.json, staged .blend, per-feature verdict table.

## Check

Every critical feature has a named verdict and proof view; no global decimal score substitutes.

## Failure clue

Mesh count or detail count used as proof of likeness; an occluded side drawn as if seen.

## Provenance

jangtrinh/design-os-3d-blender .agents/skills/blender-image-to-3d/SKILL.md and references/review-rubric.md

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:rebuild-a-reference-in-native-blender-with-per-feature-verdicts provenance names 'jangtrinh design os 3d blender'
- uses [blender](../tool/blender.md) (`tool:blender`): method:rebuild-a-reference-in-native-blender-with-per-feature-verdicts summary names 'blender'
