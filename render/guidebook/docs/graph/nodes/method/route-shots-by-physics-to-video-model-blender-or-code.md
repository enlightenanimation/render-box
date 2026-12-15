# Route each shot to a video model, Blender or code by its physics

Method · `method:route-shots-by-physics-to-video-model-blender-or-code`

Assign organic motion (fire, water, smoke, crowds) to a locked-camera video model, precise rigid or layered objects to Blender, and line art, scales and dials to code; drive image models with grey geometric layout masks.

- Source: https://github.com/win-hao/music-mv/blob/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/claude-promo/references/03-visual-and-prompts.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/wish-motion/skills)
- Also called: blender vs ai video vs code, layered product advert from locked stills, layout mask image prompt, three route shot assignment, 静帧锁品牌 代码合片

## When to use

A short film of many shots mixes natural phenomena, precise mechanisms and graphic diagrams.

## Decide

Organic, random motion -> AI video with a locked camera; rigid precise objects -> Blender physical render; 2D precise lines, text and scales -> code at frame rate; symmetric quick cuts -> rotate an aligned still; without Blender, split its shots between code and AI video by material.

## Inputs

Shot list with subject and material; grey 2048x1152 layout guide images; image and video model access.

## Method

1) Tag each shot by physical property. 2) Generate first frames with the layout mask prompt ('use the input image strictly as a layout guide', fill dark and light regions with named subject and background, no text). 3) Align frames to the geometric anchor and scale proportionally only. 4) Render each route to the same 1920x1080 60 fps spec. In adverts, keep logos and lettering in approved stills, generate only the splashes, and cut in code on the beat.

## Expected artifact

A shot table with a route per shot and aligned first frames.

## Check

Contact sheet of aligned frames: anchor within tolerance, no stretched subjects.

## Failure clue

Gears and dials smeared by a video model; text in generated frames; subjects stretched to force equal sizes.

## Provenance

https://github.com/win-hao/music-mv (claude-promo/references/03-visual-and-prompts.md)

## Links

- part of [music-mv](../repo/win-hao--music-mv.md) (`repo:win-hao/music-mv`): method:route-shots-by-physics-to-video-model-blender-or-code provenance names 'win hao music mv'
- uses [blender](../tool/blender.md) (`tool:blender`): method:route-shots-by-physics-to-video-model-blender-or-code summary names 'blender'

## Linked from

- [Pick a video production route per asset, with real UI capture](pick-a-video-production-route-per-asset-with-real-ui-capture.md) (`method:pick-a-video-production-route-per-asset-with-real-ui-capture`) alternative to this
