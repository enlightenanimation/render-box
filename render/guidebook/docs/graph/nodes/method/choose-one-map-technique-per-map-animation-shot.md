# Choose one map technique per map animation shot

Method · `method:choose-one-map-technique-per-map-animation-shot`

For an animated map shot pick exactly one technique: a static satellite image, Mapbox, MapLibre, MapTiler or CesiumJS, by need for keys, 3D buildings, annotations or terrain flythrough.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/packages/skills/skills/remotion-maps/SKILL.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: cesium flythrough, map animation, mapbox video, maplibre
- 'map animation' also names, in rank order: `skill:render-box-data-and-documentary-story`, `skill:render-box-map-story-and-terrain-flythrough`
- 'maplibre' also names, in rank order: `repo:maplibre/maplibre-gl-js`

## When to use

A video needs a map: route, zoom to a place, flythrough.

## Decide

Static image when only overlays move; MapLibre when no key is allowed; Mapbox for globe and 3D buildings; MapTiler for drawing on borders and rivers; Cesium for terrain flight.

## Inputs

The intended shot, key availability.

## Method

Decide the technique from the shot, load only its guide, and animate camera and overlays from the frame number.

## Expected artifact

A map composition using one technique.

## Check

Render frames across the move and check tiles are loaded in every frame.

## Failure clue

Missing tiles on rendered frames; mixing techniques in one shot.

## Provenance

remotion-dev/remotion packages/skills/skills/remotion-maps/SKILL.md

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:choose-one-map-technique-per-map-animation-shot provenance names 'remotion dev remotion'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:choose-one-map-technique-per-map-animation-shot provenance names 'remotion'
