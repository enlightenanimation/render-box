# Score reconstruction models under one fixed render protocol

Method · `method:score-reconstruction-models-under-one-fixed-render-protocol`

Compare 3D generators only after rendering every output with the same cameras, lights and normalisation, then measuring against the input views.

- Also called: compare image to 3d models, fixed blender protocol

## When to use

Choosing between image-to-3D or reconstruction models for a job.

## Decide

Pick the model whose meshes score best under a protocol fixed before any model runs.

## Inputs

Shared input images; each model's mesh; a fixed Blender scene (camera rig, lights, scale normalisation).

## Method

Normalise each mesh to a unit box; render the same views; measure silhouette IoU and image similarity to the inputs plus mesh stats; rank.

## Expected artifact

Per-model scores and renders, and the winning mesh.

## Check

Same render settings hash for every model; score differences larger than repeat-run noise.

## Failure clue

A model wins only because of scale or orientation, visible as misaligned silhouettes.

## Provenance

repo:dreamers-laboratory/image-to-3d-pipeline; post:2129629443039932467

## Links

- cites [image-to-3d-pipeline](../repo/dreamers-laboratory--image-to-3d-pipeline.md) (`repo:dreamers-laboratory/image-to-3d-pipeline`)

## Linked from

- [Compare agent harnesses and models in clean-room workspaces](compare-agent-harnesses-in-clean-room-workspaces.md) (`method:compare-agent-harnesses-in-clean-room-workspaces`) alternative to this
