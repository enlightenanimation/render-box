# Upscale a 3D asset through its orbit video

Method · `method:upscale-a-3d-asset-through-its-orbit-video`

Render an orbit video of a low-detail 3D asset, upscale it with a video super-resolution model, then refit the 3D representation to the sharper frames.

- Source: https://arxiv.org/html/2406.00609v1
- Status: proposed
- First published 2024-06-02 (day; first version of the paper) · [source](https://arxiv.org/abs/2406.00609v1)
- Also called: 3D super resolution, SuperGaussian
- 'supergaussian' also names, in rank order: `paper:supergaussian`

## When to use

A generated or scanned asset looks soft in close-ups.

## Decide

Upscale in video space for temporal consistency, then bake back to 3D.

## Inputs

Low-resolution 3D asset; camera orbit.

## Method

Render orbit frames; run video upscaling; refit Gaussians or textures to the upscaled frames with known cameras; render a check orbit.

## Expected artifact

Sharper 3D asset.

## Check

Held-out views of the refit asset match upscaled frames; no view-dependent flicker.

## Failure clue

Detail differs between views: the upscaler hallucinated inconsistently.

## Provenance

paper:supergaussian; saved reference

## Links

- part of [SuperGaussian](../paper/supergaussian.md) (`paper:supergaussian`): method:upscale-a-3d-asset-through-its-orbit-video provenance names 'supergaussian'
