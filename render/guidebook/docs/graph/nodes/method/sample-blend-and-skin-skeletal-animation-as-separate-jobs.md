# Sample, blend and skin skeletal animation as separate jobs

Method · `method:sample-blend-and-skin-skeletal-animation-as-separate-jobs`

Run runtime character animation as a chain of small data-oriented jobs: sample each clip at its time into local transforms, blend layers by weight (with per-joint masks and additive layers), convert local to model space, then skin the mesh.

- Source: https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/CHANGES.md
- First published 2015-08-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/guillaumeblanc/ozz-animation)
- Also called: additive animation, animation blending, ozz animation, skeletal animation, skinning
- 'ozz animation' also names, in rank order: `repo:guillaumeblanc/ozz-animation`
- 'skeletal animation' also names, in rank order: `method:rig-spine-skeleton-json-from-separated-part-images`
- 'skinning' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`

## When to use

A program must play, mix and skin skeletal animations headless or in an engine.

## Decide

Full-body crossfade: normal blending with weights; upper-body actions: per-joint weight masks; small overlays: additive layers; offline, reduce keyframes within a tolerance before shipping.

## Inputs

Skeleton and animation archives (converted from glTF or FBX), mesh with skin weights.

## Method

Convert assets offline; per frame sample each animation; blend; local-to-model; attach props to joint matrices; skin vertices; parallelise per character.

## Expected artifact

Posed skeleton matrices and skinned meshes per frame.

## Check

Optimised animation stays within the chosen error tolerance; sampled poses match the source at keyframes.

## Failure clue

Blending model-space matrices instead of local transforms; masks that do not sum sensibly.

## Provenance

guillaumeblanc/ozz-animation samples/playback, blend, partial_blend, additive, attach, skinning, optimize, multithread

## Links

- part of [ozz-animation](../repo/guillaumeblanc--ozz-animation.md) (`repo:guillaumeblanc/ozz-animation`): method:sample-blend-and-skin-skeletal-animation-as-separate-jobs provenance names 'guillaumeblanc ozz animation'
- uses [FBX](../format/fbx.md) (`format:fbx`): method:sample-blend-and-skin-skeletal-animation-as-separate-jobs inputs names 'fbx'
- uses [glTF](../format/gltf.md) (`format:gltf`): method:sample-blend-and-skin-skeletal-animation-as-separate-jobs inputs names 'gltf'
