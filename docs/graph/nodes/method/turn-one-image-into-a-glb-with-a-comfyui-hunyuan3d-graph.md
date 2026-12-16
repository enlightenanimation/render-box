# Turn one image into a GLB with a ComfyUI Hunyuan3D graph

Method · `method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph`

A fixed ComfyUI API graph: load Hunyuan3D 2.1, CLIP-vision encode the image, sample a 3D latent, decode to a voxel field, extract a surface-net mesh and save GLB; text-to-3D prepends a text-to-image step.

- Source: https://github.com/islandmed/sculptforge/blob/fdc00bd5d5f94af9962cd3e8ee22ea45b32f0357/CHANGELOG.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/islandmed/SculptForge)
- Also called: ComfyUI 3D, Hunyuan3D 2.1, image to 3D
- 'image to 3d' also names, in rank order: `method:generate-a-textured-mesh-from-one-image-with-trellis2-in-comfyui`, `model:microsoft/trellis`, `method:game-dev-character-model`, `model:hunyuan-3d-3-6`

## When to use

A sculpting or 3D pipeline needs a base mesh from a sketch, photo or text prompt.

## Decide

Use image-only conditioning with a centred crop; a text prompt first becomes a single centred object image.

## Inputs

Input image (or prompt), Hunyuan3D 2.1 checkpoint, ComfyUI.

## Method

Load the checkpoint; encode the image with CLIP vision; build conditioning; sample the empty 3D latent (about 30 steps, flow sampling); VAE-decode with an octree resolution; voxel-to-mesh with surface nets at a threshold; save GLB; import into the sculpt app for detailing.

## Expected artifact

A GLB mesh of the object.

## Check

Mesh is watertight enough to sculpt and its silhouette matches the input from the front view.

## Failure clue

Background included in the mesh, threshold too low giving blobs, off-centre input cropping the object.

## Provenance

repo:islandmed/sculptforge integrations/comfyui/workflows/hunyuan3d-image-to-3d.json

## Links

- part of [SculptForge](../repo/islandmed--sculptforge.md) (`repo:islandmed/sculptforge`): method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph trigger names 'sculpting'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph summary names 'glb'
- uses [Hunyuan3D 2 (2MV)](../model/tencent--hunyuan3d-2.md) (`model:tencent/hunyuan3d-2`): method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph summary names 'hunyuan3d 2'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph summary names 'comfyui'
