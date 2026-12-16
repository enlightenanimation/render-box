# Light a neon night street in physical units

Method · `method:light-a-neon-night-street-in-physical-units`

Recipe in physical units for a rainy neon street: manual exposure EV100 5.5-7, sign emissives 300-700 nits, a warm point light per shopfront, dim sky gradient, height fog with volumetric halos, wet ground.

- Source: https://github.com/meshy-dev/threert/blob/127d7a4ab563bf6ea71d372011845701d70b9604/.claude/skills/threert-scene-authoring/references/lighting-atmosphere.md
- First published 2026-11-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/meshy-dev/ThreeRT)
- Also called: neon street lighting, night exposure EV100, nits emissive

## When to use

A night urban scene in a physically based renderer looks flat or washed out.

## Decide

Use many small coloured lights with finite range and varied temperatures; no sun at night; keep fog radiance low.

## Inputs

Scene with emissive signs, shopfronts, lamps, sky and fog controls.

## Method

Set exposure; emissive signs 300-700 nits (feature signs 700+); shopfronts 60-120 nits plus a 250-600 cd point light, range 9-12 m, 2700-3500 K; windows 15-45 nits; sky zenith 0.1-0.4 and horizon 1-2 nits with a warm glow; exponential height fog with volumetric scattering, fog radiance at most 0.1 nits; wetness 1 and moderate rain; daylight instead uses a ~100000 lux sun and fog at most 0.002.

## Expected artifact

Night street render with colour pools, halos and readable depth.

## Check

Compare with night references for colour spill, halos down the street and no washed-out haze.

## Failure clue

One global white light reads as CG; fog too bright washes out; concentric rain ripples everywhere.

## Provenance

github.com/meshy-dev/threert .claude/skills/threert-scene-authoring/references/lighting-atmosphere.md

## Links

- part of [ThreeRT](../repo/meshy-dev--threert.md) (`repo:meshy-dev/threert`): method:light-a-neon-night-street-in-physical-units provenance names 'meshy dev threert'
