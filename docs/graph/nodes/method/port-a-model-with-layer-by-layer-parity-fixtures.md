# Port a model with layer-by-layer parity fixtures

Method · `method:port-a-model-with-layer-by-layer-parity-fixtures`

When porting a generative pipeline to another framework, test each layer, sampler and renderer against fixtures from the reference implementation, then the next port against the first.

- Source: https://github.com/bingeljell/image-to-3dlab/blob/019edc47351e8d0a5734517f1c286213456cfc9c/hunyuan_mlx/paint/README.md
- First published 2026-08-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/Bingeljell/image-to-3dlab)
- Also called: model port verification, parity tests
- 'model port verification' also names, in rank order: `method:gate-a-gpu-port-of-a-model-by-parity-with-the-reference`
- 'parity tests' also names, in rank order: `verifier:cross-language-parity-fixtures-for-seeded-svg`

## When to use

Porting a model (PyTorch to MLX, Python to Swift) for on-device or faster inference.

## Decide

Check parity per component (attention, VAE, UNet, scheduler, rasterizer) before end to end.

## Inputs

Reference implementation; saved inputs and outputs per component.

## Method

1. Dump fixtures from the reference per layer. 2. Port and compare within tolerance per component. 3. Chain: second port tested against the first port's fixtures. 4. Then run the whole pipeline and record time and memory.

## Expected artifact

Ported pipeline producing matching meshes/textures, with a parity suite.

## Check

Per-component tolerance tests; final GLB compared visually and by numbers.

## Failure clue

End-to-end drift with no component localisation; scheduler step mismatch.

## Provenance

ZimengXiong/Hunyuan3D-Swift python/*/tests and Tests/*ParityTests

## Links

- part of [AssetFurnace (image-to-3dlab)](../repo/bingeljell--image-to-3dlab.md) (`repo:bingeljell/image-to-3dlab`): graph-locators.json: definition read in bingeljell/image-to-3dlab at 019edc47351e8d0a5734517f1c286213456cfc9c, hunyuan_mlx/paint/README.md
- part of [Hunyuan3D-Swift](../repo/zimengxiong--hunyuan3d-swift.md) (`repo:zimengxiong/hunyuan3d-swift`): method:port-a-model-with-layer-by-layer-parity-fixtures provenance names 'zimengxiong hunyuan3d swift'
- uses [MLX](../tool/mlx.md) (`tool:mlx`): method:port-a-model-with-layer-by-layer-parity-fixtures trigger names 'mlx'
