# Prompt an image model for a four-quadrant foliage atlas

Method · `method:prompt-an-image-model-for-a-four-quadrant-foliage-atlas`

Ask an image model for one square RGBA atlas split into four equal quadrants with real transparency, padding and no labels, one foliage element per quadrant, for PBR vegetation.

- Source: https://github.com/pelicanmapping/osgearth/blob/eb632e4e7a5b5296cb663352f17db8ac70aa2253/data/prestige/vegetation/pbr/source/prompts.json
- First published 2010-09-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/pelicanmapping/osgearth)
- Also called: alpha cards, foliage albedo, texture atlas prompt

## When to use

A terrain engine needs vegetation billboard textures.

## Decide

One atlas per material set; padding so nothing crosses the centre lines; no grid lines or text.

## Inputs

Plant species per quadrant, resolution.

## Method

Write the prompt with use case, asset type, exact layout and per-quadrant content; record the tool and date beside the prompts.

## Expected artifact

A 2048x2048 RGBA atlas ready to slice.

## Check

Alpha channel present; no pixels crossing quadrant borders.

## Failure clue

Fake checkerboard transparency; content bleeding across quadrants.

## Provenance

pelicanmapping/osgearth data/prestige/vegetation/pbr/source/prompts.json

## Links

- part of [osgEarth](../repo/pelicanmapping--osgearth.md) (`repo:pelicanmapping/osgearth`): method:prompt-an-image-model-for-a-four-quadrant-foliage-atlas provenance names 'pelicanmapping osgearth'
