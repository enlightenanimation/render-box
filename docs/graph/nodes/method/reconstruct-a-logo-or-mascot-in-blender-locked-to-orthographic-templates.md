# Reconstruct a logo or mascot in Blender locked to orthographic templates

Method · `method:reconstruct-a-logo-or-mascot-in-blender-locked-to-orthographic-templates`

Treat supplied templates as the contract: segment parts, register front, side, back and top views into one coordinate frame, test that one rigid model can satisfy them, build meshes from extracted contours, then fit and repair until every view passes.

- Source: https://github.com/roble3/cc-blender-skill/blob/a2634b588e80265e796aa53f8ab178d75105c2af/plugin/skills/contour-to-mesh/SKILL.md
- First published 2026-04-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/RobLe3/cc-blender-skill)
- Also called: 1:1 logo model, mascot reconstruction, reference to 3D, wireframe to 3D

## When to use

A brand mascot, logo or product must match supplied sheets exactly, and plausible generated geometry keeps being rejected.

## Decide

Measure before modelling; when views contradict, pick a canonical source view and record the conflict instead of averaging.

## Inputs

Orthographic templates or wireframes, texture atlas, part list.

## Method

Analyse references into a manifest (masks, part counts, bounding boxes). Segment overlapping parts. Register views to a shared scale and origin. Run a constraint check that one rigid model can satisfy all views and choose a canonical policy. Extrude meshes from contours of the front view and add depth from side and top. Fit UVs per part to atlas regions. Render flat silhouettes per view, compare, queue repairs, repeat, and export glTF only after all views pass.

## Expected artifact

A Blender model and GLB matching each template, plus per-view fit reports.

## Check

Per-view silhouette IoU, bbox, centroid and landmark errors under thresholds.

## Failure clue

Primitive approximations decorated to look close; views registered at different scales so fixing one breaks another.

## Provenance

roble3/cc-blender-skill plugin/skills/reference-to-3d, mascot-logo-reconstruction, orthographic-registration, multiview-constraint-solver, contour-to-mesh

## Links

- part of [cc-blender-skill](../repo/roble3--cc-blender-skill.md) (`repo:roble3/cc-blender-skill`): method:reconstruct-a-logo-or-mascot-in-blender-locked-to-orthographic-templates provenance names 'roble3 cc blender skill'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:reconstruct-a-logo-or-mascot-in-blender-locked-to-orthographic-templates expected_artifact names 'glb'
- uses [blender](../tool/blender.md) (`tool:blender`): method:reconstruct-a-logo-or-mascot-in-blender-locked-to-orthographic-templates expected_artifact names 'blender'
- uses [Multiview silhouette and landmark fit report](../verifier/multiview-silhouette-and-landmark-fit-report.md) (`verifier:multiview-silhouette-and-landmark-fit-report`): read in roble3/cc-blender-skill at a2634b588e80: plugin/skills/contour-to-mesh/SKILL.md

## Linked from

- [Multiview silhouette and landmark fit report](../verifier/multiview-silhouette-and-landmark-fit-report.md) (`verifier:multiview-silhouette-and-landmark-fit-report`) verifies this
