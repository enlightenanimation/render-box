# Order a three.js post-processing chain around the output pass

Method · `method:order-a-three-js-post-processing-chain-around-the-output-pass`

With a composer, tone mapping and sRGB conversion happen in the output pass: render to a half-float target, run HDR effects (AO, bloom, DOF), then the output pass, then display-space effects (SMAA, FXAA, grain); give the composer an MSAA target.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/postprocessing-pipeline/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: bloom, effectcomposer, gtao, outputpass, smaa

## When to use

Adding bloom, AO, antialiasing or screen effects, or a scene turns dark, banded or jagged after adding a composer.

## Decide

MSAA render target for WebGL2 sharpness, SMAA after the output pass otherwise; bloom threshold near 1 with HDR emissives; port to the WebGPU render pipeline with node passes when on WebGPU.

## Inputs

Renderer type, desired effects.

## Method

Build the chain in the four-stage order; size every pass on resize; check the canvas antialias flag no longer applies; compare against the unprocessed render for colour shifts.

## Expected artifact

A composer chain whose colours match the direct render plus the intended effects.

## Check

Side-by-side with direct rendering shows the same tone and no banding; edges stay smooth.

## Failure clue

Dark flat image means no output pass; effects on tone-mapped colours mean the output pass sits too early; jaggies mean the composer target lacks MSAA.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/postprocessing-pipeline/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:order-a-three-js-post-processing-chain-around-the-output-pass provenance names 'nirholas three ws'
- uses [three](../tool/three.md) (`tool:three`): method:order-a-three-js-post-processing-chain-around-the-output-pass provenance names 'three'
