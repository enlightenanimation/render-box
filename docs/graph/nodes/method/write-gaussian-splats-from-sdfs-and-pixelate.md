# Write gaussian splats from SDFs in code and render them as pixel art

Method · `method:write-gaussian-splats-from-sdfs-and-pixelate`

Generate every splat from signed distance shapes with light baked into its colour, render at a small internal size, pixelate with palette and dither, and upscale by an even integer factor (8x best) before h264 so pixel blocks stay clean.

- Source: https://github.com/codepawl/viz3d/blob/d53c16336f8f4704658d7d3591e32e10f326caf6/README.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/viz3d)
- Also called: code-built splats, pixel art splats
- 'pixel art splats' also names, in rank order: `method:sculpt-sdf-solids-and-bake-them-into-pixel-art-gaussian-splats`, `repo:cobanov/pixelart-gaussiansplat`

## When to use

A pixel-art still or film with soft volumetric shapes is wanted without meshes or captures.

## Decide

Bake light into splat colour; choose even nearest-neighbour upscales so chroma subsampling and 8x8 blocks do not smear pixels.

## Inputs

Scene plan of SDF shapes, palette, style settings.

## Method

Script splat positions, scales and lit colours from SDFs; render frames at internal size; apply glow, haze, palette and dither; encode with an even nearest-neighbour upscale and low CRF.

## Expected artifact

PNG frames and an MP4.

## Check

Fraction of clean pixel blocks in the encoded film (reported 100% at 8x).

## Failure clue

Odd upscale factor such as 5x leaves smeared pixel edges after encoding.

## Provenance

plugins/make-pixel-splats/skills/make-pixel-splats/SKILL.md

## Links

- part of [viz3d](../repo/codepawl--viz3d.md) (`repo:codepawl/viz3d`): method:write-gaussian-splats-from-sdfs-and-pixelate locator names 'codepawl viz3d'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in codepawl/viz3d at d53c16336f8f: plugins/make-pixel-splats/skills/make-pixel-splats/SKILL.md names 'ffmpeg'
- verifies [MP4](../format/mp4.md) (`format:mp4`): method:write-gaussian-splats-from-sdfs-and-pixelate expected_artifact names 'mp4'
