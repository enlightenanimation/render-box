# Upscale a plate in temporal windows, then join

Method · `method:upscale-a-plate-in-temporal-windows-then-join`

Upscale long footage with a video restoration model in overlapping temporal chunks, merge chunk boundaries, composite back and join the windows into one plate.

- Source: https://github.com/ainvfx/ainvfx-paintaplate/blob/63eb2b2484a2412bdbcb10656e3b52c2fe7ef500/web/workflows/upscale.json
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/AInVFX/ainvfx-paintaplate)
- Also called: SeedVR2 upscale, windowed video upscale

## When to use

Footage is too long for one upscale pass in VRAM.

## Decide

Chunk by frames with overlap, merge temporally, then a separate join step.

## Inputs

Plate, chunk size, model.

## Method

Preprocess; encode tiled; split into temporal chunks; condition and sample each; merge; decode tiled; post-process colour; save frames per window; join windows into plate and movie.

## Expected artifact

Upscaled plate.

## Check

Check seams at chunk boundaries; frame count unchanged.

## Failure clue

Visible pops at window joins; colour drift between windows.

## Provenance

ainvfx/ainvfx-paintaplate web/workflows/upscale.json, upscale_export.json

## Links

- alternative to [video.upscale](../op/video.upscale.md) (`op:video.upscale`): chunked diffusion upscale with explicit window join
- part of [ainvfx-paintaplate](../repo/ainvfx--ainvfx-paintaplate.md) (`repo:ainvfx/ainvfx-paintaplate`): method:upscale-a-plate-in-temporal-windows-then-join provenance names 'ainvfx ainvfx paintaplate'
