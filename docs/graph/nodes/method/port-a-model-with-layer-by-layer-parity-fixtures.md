# Port a model with layer-by-layer parity fixtures

Method · `method:port-a-model-with-layer-by-layer-parity-fixtures`

When porting a generative pipeline to another framework, test each layer, sampler and renderer against fixtures from the reference implementation, then the next port against the first.

- Also called: model port verification, parity tests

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

- part of [Hunyuan3D-Swift](../repo/zimengxiong--hunyuan3d-swift.md) (`repo:zimengxiong/hunyuan3d-swift`)
- uses [MLX](../tool/mlx.md) (`tool:mlx`)

## Linked from

- [Port a terminal UI with cell-grid parity fixtures and written deviations](port-a-terminal-ui-with-cell-grid-parity-fixtures-and-written-deviations.md) (`method:port-a-terminal-ui-with-cell-grid-parity-fixtures-and-written-deviations`) alternative to this
