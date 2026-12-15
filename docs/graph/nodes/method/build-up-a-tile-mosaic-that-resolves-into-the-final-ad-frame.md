# Build up a tile mosaic that resolves into the final ad frame

Method · `method:build-up-a-tile-mosaic-that-resolves-into-the-final-ad-frame`

Ad film where tens of thousands of instanced tiles, coloured from the supplied ad image, are laid down and finally flip to reveal readable text matching that image.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/tanabe-fragm-322001.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: final frame equals image, instanced tiles ad, tile mosaic reveal

## When to use

The end frame is a fixed image (an ad) and the film should hide that until the last seconds.

## Decide

Use the image only as a colour source for tiles, not a texture; keep text tiles in background colour until the reveal.

## Inputs

The final ad image, button label, duration, resolution.

## Method

Instance one mesh per tile on a 16:9 grid; vary pose, thickness and material per tile; colour by sampling the image; build outward from a start point while the camera pulls back; flip text/logo tiles in reading order at the end; render via seek(t), headless capture and ffmpeg.

## Expected artifact

A 30 s MP4 whose last frame matches the ad.

## Check

Compare the last frame with the source image (layout and readable text); avoid exact top-down camera to prevent a 90 degree flip.

## Failure clue

Text shapes visible early because text tiles were coloured from the start; camera flips at the top-down hold.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (tile mosaic ad prompt)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:build-up-a-tile-mosaic-that-resolves-into-the-final-ad-frame provenance names 'yihui dev awesome opus5 5 videos'
- uses [three](../tool/three.md) (`tool:three`): read in yihui-dev/awesome-opus5-5-videos at 92aee2f586ac: prompts/tanabe-fragm-322001.md names 'three'
