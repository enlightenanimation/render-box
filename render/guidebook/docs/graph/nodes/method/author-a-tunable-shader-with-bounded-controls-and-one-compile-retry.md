# Author a tunable shader with bounded controls and one compile retry

Method · `method:author-a-tunable-shader-with-bounded-controls-and-one-compile-retry`

Write a procedural shader effect or fill that exposes only the values users tune, keeps numeric ranges bounded with useful defaults, animates from an absolute clock, and on a compile error makes one minimal fix before reporting.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/plugins/figma/skills/figma-shaders/SKILL.md
- First published 2025-04-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/opencode)
- Also called: figma shader, procedural fill, shader authoring, wgsl effect

## When to use

An agent is asked to create or change a shader effect or procedural fill.

## Decide

Expose per-layer tunables; hardcode implementation detail; declare animation and pointer use in metadata exactly when the code reads them.

## Inputs

Shader module template, parameter schema, effect or fill kind.

## Method

Start from the required module shape. Use absolute time (seconds) so skipped frames do not change the look. For effects sample the input raster deliberately; for fills assume none. Set animated and mouse flags to match the code. On a build error, apply the smallest correction from the compiler output and retry once; if it still fails, surface the error.

## Expected artifact

A compiled shader with bounded, named controls.

## Check

Compile succeeds; the preview animates only when flagged as animated.

## Failure clue

Endless rewrite loops on compile errors, or a frame-counter animation that jumps on dropped frames.

## Provenance

anomalyco/opencode packages/plugins/figma/skills/{figma-shaders,figma-generative-plugins}

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`): method:author-a-tunable-shader-with-bounded-controls-and-one-compile-retry provenance names 'anomalyco opencode'
- uses [Figma](../tool/figma.md) (`tool:figma`): method:author-a-tunable-shader-with-bounded-controls-and-one-compile-retry provenance names 'figma'
