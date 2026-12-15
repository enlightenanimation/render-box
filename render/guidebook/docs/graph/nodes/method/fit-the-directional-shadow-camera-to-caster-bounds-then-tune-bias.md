# Fit the directional shadow camera to the casters, then tune bias

Method · `method:fit-the-directional-shadow-camera-to-caster-bounds-then-tune-bias`

Shadows need four switches on; after that most ugly shadows come from a wrong-sized orthographic shadow camera, so fit it to the casters' bounding sphere, pick a map size, then tune bias and normal bias against acne and peter-panning.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/shadows-that-look-right/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: peter panning, shadow acne, shadow map, three.js shadows

## When to use

Shadows are missing, blocky, striped, detached, clipped, flickering or too slow in three.js.

## Decide

Directional light for sun scenes; ShadowMaterial ground catcher for a shadow under a lone model; freeze the shadow map for static scenes; soften with shadow radius on PCF.

## Inputs

Scene bounds, the key light, the receivers.

## Method

Enable the renderer shadow map, the light, and cast/receive flags on every traversed mesh; compute the casters' bounding sphere and set the shadow camera extents and near/far around it; choose map size; raise bias for acne and normal bias for curved surfaces until peter-panning appears, then back off; refit when extents change.

## Expected artifact

Sharp, attached, unclipped shadows at the chosen map size.

## Check

No stripes on lit faces, contact shadows touch the base, no cut-off edge across the scene.

## Failure clue

Stripes mean too little bias; floating shadows mean too much; clipped edges mean the 10-unit default camera.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/shadows-that-look-right/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:fit-the-directional-shadow-camera-to-caster-bounds-then-tune-bias provenance names 'nirholas three ws'
- uses [three](../tool/three.md) (`tool:three`): method:fit-the-directional-shadow-camera-to-caster-bounds-then-tune-bias trigger names 'three'
