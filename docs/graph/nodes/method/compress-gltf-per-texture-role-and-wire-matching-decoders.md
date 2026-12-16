# Compress glTF per texture role and wire matching decoders

Method · `method:compress-gltf-per-texture-role-and-wire-matching-decoders`

Shrink glTF for the web by choosing geometry compression (Draco or meshopt) and texture codecs by role (ETC1S for colour, UASTC for normals, WebP/AVIF for download size), then configure the loader with each decoder the output needs.

- Source: https://github.com/cloudai-x/threejs-skills/blob/0e181866f095b5f06d005133876e926515390d95/skills/threejs-asset-pipeline/SKILL.md
- First published 2026-01-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/CloudAI-X/threejs-skills)
- Also called: draco meshopt, gltf compression, gltf-transform optimize, ktx2 etc1s uastc

## When to use

A glTF/GLB is too large to download or too heavy in GPU memory for a three.js scene.

## Decide

GPU-compressed KTX2 when VRAM matters, WebP/AVIF when download size matters; UASTC for normal maps to avoid artifacts.

## Inputs

The source GLB, target platform, size budget.

## Method

Inspect and validate the file first. Run an optimize pass with chosen geometry compression and texture format, capping texture size without enlarging. Use separate codecs per texture role. Register the matching decoders (Draco, meshopt, KTX2 transcoder) on the loader before loading. Validate the output again and load it in the target renderer.

## Expected artifact

A smaller GLB that loads with the configured decoders.

## Check

Validator reports no errors; file and texture memory drop; a render comparison shows no visible normal-map banding.

## Failure clue

Load fails because a decoder was not registered, or normal maps show block artifacts from colour-oriented compression.

## Provenance

cloudai-x/threejs-skills skills/threejs-asset-pipeline/SKILL.md

## Links

- part of [threejs-skills](../repo/cloudai-x--threejs-skills.md) (`repo:cloudai-x/threejs-skills`): method:compress-gltf-per-texture-role-and-wire-matching-decoders provenance names 'cloudai x threejs skills'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:compress-gltf-per-texture-role-and-wire-matching-decoders trigger names 'glb'
- uses [gltf-transform](../tool/gltf-transform.md) (`tool:gltf-transform`): read in cloudai-x/threejs-skills at 0e181866f095: skills/threejs-asset-pipeline/SKILL.md names 'gltf transform'
