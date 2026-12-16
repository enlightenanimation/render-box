# Calibrate a Blender look to a reference by image statistics

Method · `method:calibrate-a-blender-look-to-a-reference-by-image-statistics`

Match materials, lights, glow, crop and colour management to a reference image by comparing measured brightness, saturation, hue, bbox extent and mask statistics between render and reference, adjusting one group at a time.

- Source: https://github.com/roble3/cc-blender-skill/blob/a2634b588e80265e796aa53f8ab178d75105c2af/plugin/skills/reference-look-calibration/SKILL.md
- First published 2026-04-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/RobLe3/cc-blender-skill)
- Also called: colour statistics, look calibration, match reference look

## When to use

A model's render is judged too bright, desaturated, off-hue or wrongly glowing against a supplied original.

## Decide

Change one parameter group per pass and keep it only if the measured gap shrinks.

## Inputs

Reference image, current render with the same camera crop, subject mask.

## Method

Render at the reference crop; compute per-mask mean luminance, saturation, hue histogram and extent for both; rank the largest gaps; adjust exposure or view transform, then key and fill, then base colours and emission, re-rendering after each; stop when all gaps are within tolerance.

## Expected artifact

Calibrated scene and a before/after statistics table.

## Check

Statistic gaps under tolerance; side-by-side review.

## Failure clue

Fixing brightness through materials when the view transform is wrong; changing several groups at once and losing which helped.

## Provenance

roble3/cc-blender-skill plugin/skills/reference-look-calibration/SKILL.md

## Links

- part of [cc-blender-skill](../repo/roble3--cc-blender-skill.md) (`repo:roble3/cc-blender-skill`): method:calibrate-a-blender-look-to-a-reference-by-image-statistics provenance names 'roble3 cc blender skill'
- uses [blender](../tool/blender.md) (`tool:blender`): method:calibrate-a-blender-look-to-a-reference-by-image-statistics provenance names 'blender'
