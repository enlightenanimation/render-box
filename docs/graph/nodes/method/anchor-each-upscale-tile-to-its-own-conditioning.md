# Anchor each upscale tile to its own conditioning

Method · `method:anchor-each-upscale-tile-to-its-own-conditioning`

Tiled video refinement where every tile is conditioned on its own crop of the plate, references and re-encoded text, sampled over one shared noise field and crossfaded with overlap, instead of inheriting refined neighbour borders.

- Source: https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/docs/LAWS.md
- Also called: tile seams, tiled upscaling, video upscale 4k

## When to use

Upscaling video beyond a diffusion model's training resolution on one GPU.

## Decide

Overlap borders with full-window denoise per tile; anchor to ground truth not neighbours, because inherited borders compound registration drift.

## Inputs

An already-upscaled plate latent, video and image references, optional text.

## Method

Split into training-size windows; crop every conditioning input per tile; denoise each whole window on a shared noise field; weight-normalised crossfade in latent and pixel space; log per-tile drift by cross-correlation against the plate.

## Expected artifact

A 4K or 8K refined video without tile seams.

## Check

Drift probe per tile stays near zero; no visible seams at crossfades.

## Failure clue

Drift growing along a row of tiles (sequential frozen borders).

## Provenance

https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/docs/LAWS.md

## Links

- part of [ComfyUI-Tessera](../repo/hashu786--comfyui-tessera.md) (`repo:hashu786/comfyui-tessera`)
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)

## Linked from

- [Render a large poster as exact tiles under one camera](render-a-large-poster-as-exact-tiles-under-one-camera.md) (`method:render-a-large-poster-as-exact-tiles-under-one-camera`) alternative to this
