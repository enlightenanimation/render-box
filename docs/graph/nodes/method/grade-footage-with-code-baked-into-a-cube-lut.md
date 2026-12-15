# Grade footage with measured code baked into a 3D LUT

Method · `method:grade-footage-with-code-baked-into-a-cube-lut`

Write the grade as maths, bake per-pixel colour operations into a 33-cube .cube LUT that ffmpeg applies, run spatial operations (relight, masked colour) per frame in numpy first, and measure the result; framing and loops stay intact.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-video-color-grade/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: color grade with LUT, cube lut grading, deterministic color correction

## When to use

An existing clip or still needs a look or correction without regenerating pixels.

## Decide

Use a preset LUT tool when a named look fits; write your own recipe when the look must be tuned and measured.

## Inputs

Source clip, target look description or reference, optional segmentation masks.

## Method

Build the colour transform in code; bake it into a 33-cube LUT; apply masked or spatial steps per frame before the LUT; apply with ffmpeg; measure before/after statistics and compare against the target; keep frame count and timing.

## Expected artifact

Graded clip plus a reusable .cube file that loads in common editors.

## Check

Frame count and duration unchanged; measured channel statistics move toward the target; loop seam still seamless.

## Failure clue

Banding or clipped highlights from a LUT built in the wrong input domain.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-video-color-grade/SKILL.md ; examples/looks.json

## Links

- alternative to [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): hand-written measured recipe instead of a learned match to a reference
- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:grade-footage-with-code-baked-into-a-cube-lut provenance names 'scenario labs skills'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:grade-footage-with-code-baked-into-a-cube-lut method names 'ffmpeg'
- uses [numpy](../tool/numpy.md) (`tool:numpy`): method:grade-footage-with-code-baked-into-a-cube-lut summary names 'numpy'
