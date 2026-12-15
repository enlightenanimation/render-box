# Keep an EXR master and qualify the denoised derivative separately

Method · `method:keep-an-exr-master-and-qualify-the-denoised-derivative-separately`

An experimental CAD path tracer exports progressive EXR masters, treats any denoised image as a separate derivative behind its own quality gate, and measures camera, light and object motion separately before animation.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/docs/penumbra/README.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: denoise qualification, penumbra renderer, product render gate

## When to use

Adding product-visualisation rendering (materials, glass, caustics, animation) to a CAD tool or harness.

## Decide

Never ship the denoised image as the master; qualify each optical feature with its own gate before enabling it.

## Inputs

CAD geometry with material assignments, HDRI, sample budget

## Method

Render progressively to an EXR master. Produce the denoised image as a derivative and accept it only through a reversible image-quality gate against the master. Qualify each material and optical effect (rough and polished conductors, dielectrics, thin films, caustics) with an analytic or mesh reference case. For animation, measure camera, light and object motion each on its own before a sequence export.

## Expected artifact

EXR master, gated denoised derivative, contact sheets per qualification case

## Check

denoise gate passes against the master; each optical case matches its reference

## Failure clue

denoiser smearing fine machining finishes; a sequence where a motion component was never qualified alone

## Provenance

tangency-labs/solidcraft@3ccfe251c9 docs/penumbra/; tangency-labs/solidcraft@3ccfe251c9 docs/render-materials/; tangency-labs/solidcraft@3ccfe251c9 crates/gpu/examples/

## Links

- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:keep-an-exr-master-and-qualify-the-denoised-derivative-separately provenance names 'tangency labs solidcraft'
- uses [OpenEXR](../format/exr.md) (`format:exr`): method:keep-an-exr-master-and-qualify-the-denoised-derivative-separately summary names 'exr'
