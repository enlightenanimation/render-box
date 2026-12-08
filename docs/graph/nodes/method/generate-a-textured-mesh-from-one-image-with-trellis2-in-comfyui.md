# Generate a textured mesh from one image with TRELLIS.2 in ComfyUI

Method · `method:generate-a-textured-mesh-from-one-image-with-trellis2-in-comfyui`

Single-image to GLB pipeline: remove the background, take conditioning on black, generate shape at a chosen resolution preset (512, 1024, 1024 cascade, 1536 cascade), clean the mesh to a face budget, texture it, rasterise PBR maps and export GLB.

- Also called: image to 3d, trellis2 comfyui

## When to use

Turning a product or prop image into a textured 3D asset headlessly.

## Decide

Pick the resolution preset by detail need and VRAM; fix the seed for reproducible comparisons; cap faces (about 500k) during processing.

## Inputs

One RGB(A) image; TRELLIS.2 weights.

## Method

1) Remove background to a mask. 2) Get conditioning with a black background. 3) Image-to-shape at the preset. 4) Process mesh (remesh, face budget, smoothing). 5) Shape to textured mesh. 6) Rasterise PBR at 1024-2048. 7) Export GLB and preview.

## Expected artifact

A GLB with PBR textures.

## Check

Reopen the GLB: one connected mesh under the face budget with textures bound; run a mesh audit node on it.

## Failure clue

Background halo baked into geometry; texture seams from skipping the processing step.

## Provenance

PozzettiAndrea/ComfyUI-TRELLIS2 workflows/geometry_*.json, geometry_texture.json, remove_background.json @3e696f2c

## Links

- part of [ComfyUI-TRELLIS2](../repo/pozzettiandrea--comfyui-trellis2.md) (`repo:pozzettiandrea/comfyui-trellis2`)
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`)
- uses [TRELLIS.2](../model/microsoft--trellis.2.md) (`model:microsoft/trellis.2`)
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)

## Linked from

- [LoRA fine-tune TRELLIS.2 geometry on your own meshes](lora-finetune-trellis2-geometry-on-your-own-meshes.md) (`method:lora-finetune-trellis2-geometry-on-your-own-meshes`) alternative to this
- [Mesh audit node for generated GLB](../verifier/mesh-audit-node.md) (`verifier:mesh-audit-node`) verifies this
