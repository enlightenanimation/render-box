# Write a Cesium CustomShader against feature ids and metadata

Method · `method:write-a-cesium-customshader-against-feature-ids-and-metadata`

Inject GLSL into a glTF model, 3D Tiles tileset or voxel primitive through CustomShader, reading vertex and fragment inputs, feature ids and structural metadata, with translucency mode set when writing alpha, and frame the model explicitly before judging the render.

- Source: https://github.com/zhengjie9510/webgis-demo/blob/60391a25911e22a16c728b0c8eee99e464764351/.claude/skills/cesiumjs-custom-shader/SKILL.md
- First published 2020-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/zhengjie9510/webgis-demo)
- Also called: 3d tiles shader, cesium custom shader, ext_mesh_features, metadata colour ramp, voxel shader

## When to use

Per-feature or per-vertex styling, displacement or metadata colouring is needed on Cesium models or tiles.

## Decide

Use CustomShader for GLSL access to attributes and metadata; use declarative tile styles for simple colouring, never both on one tileset; use Fabric materials for entity geometry.

## Inputs

Model or tileset URL; feature id or metadata property names; desired effect.

## Method

Create the shader with fragmentMain (and vertexMain for displacement) writing czm_modelMaterial; read featureIds and metadata from inputs; set TRANSLUCENT mode when writing alpha; attach to Model.fromGltfAsync or a tileset; after load wait until ready and frame a known target (minimumPixelSize for small models).

## Expected artifact

Tileset or model rendered with the shader effect.

## Check

Render in a sandbox page and check the expected colour at a picked feature; shader compile log free of errors.

## Failure clue

Alpha writes silently ignored in opaque mode; first post-load frame judged before tiles load.

## Provenance

https://github.com/zhengjie9510/webgis-demo/blob/60391a25911e22a16c728b0c8eee99e464764351/.claude/skills/cesiumjs-custom-shader/SKILL.md

## Links

- part of [webgis-demo](../repo/zhengjie9510--webgis-demo.md) (`repo:zhengjie9510/webgis-demo`): method:write-a-cesium-customshader-against-feature-ids-and-metadata provenance names 'zhengjie9510 webgis demo'
- uses [3D Tiles](../format/3d-tiles.md) (`format:3d-tiles`): method:write-a-cesium-customshader-against-feature-ids-and-metadata summary names '3d tiles'
- uses [glTF](../format/gltf.md) (`format:gltf`): method:write-a-cesium-customshader-against-feature-ids-and-metadata summary names 'gltf'
- uses [CesiumJS](../tool/cesium.md) (`tool:cesium`): method:write-a-cesium-customshader-against-feature-ids-and-metadata summary names '3d tiles'
