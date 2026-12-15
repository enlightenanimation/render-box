# Turn 360 video into a COLMAP rig and a Gaussian splat

Method · `method:turn-360-video-into-a-colmap-rig-and-gaussian-splat`

Pick sharp, moving frames from 360 footage, split each equirect into a fixed rig of pinhole views with known relative rotations, mask the operator, solve with COLMAP, then train gsplat with holdout metrics and export PLY and SPZ.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/334-insta360-04-pano-sfm-stage.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: 360 gaussian splatting, insta360 splat, pano sfm

## When to use

Reconstruct a scene as a splat from a consumer 360 camera.

## Decide

Treat each frame as one rig pose with known view rotations rather than independent cameras.

## Inputs

360 video or equirect photos.

## Method

Decode with ffmpeg at a fixed fps; drop blurry frames by Laplacian variance relative to the clip and near-duplicates by optical flow; render 8 to 14 perspective views per frame at 90 degree FOV with exact intrinsics; build a COLMAP rig config; mask the person holding the camera with a permissively licensed segmenter; train gsplat with MCMC densification, a Gaussian cap, scale regularization and masked loss; prune far sky Gaussians; hold out every Nth image for PSNR and SSIM; export 3DGS PLY and SPZ; render a spline flythrough.

## Expected artifact

scene.ply, scene.spz, train.json with metrics, flythrough MP4.

## Check

Holdout PSNR and SSIM reported; both files load in the viewer unchanged.

## Failure clue

Needle artifacts, operator ghost, or a failed solve from blurry or static frames.

## Provenance

repo:nirholas/three.ws prompts/archive/334-insta360-04-pano-sfm-stage.md; 335-insta360-05-splat-train-stage.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:turn-360-video-into-a-colmap-rig-and-gaussian-splat provenance names 'nirholas three ws'
- requires [gsplat](../repo/nerfstudio-project--gsplat.md) (`repo:nerfstudio-project/gsplat`): method:turn-360-video-into-a-colmap-rig-and-gaussian-splat method names 'gsplat'
- requires [COLMAP](../tool/colmap.md) (`tool:colmap`): method:turn-360-video-into-a-colmap-rig-and-gaussian-splat method names 'colmap'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:turn-360-video-into-a-colmap-rig-and-gaussian-splat method names 'ffmpeg'
- uses [Gaussian splat PLY](../format/gaussian-ply.md) (`format:gaussian-ply`): method:turn-360-video-into-a-colmap-rig-and-gaussian-splat method names '3dgs ply'
- uses [SPZ](../format/spz.md) (`format:spz`): method:turn-360-video-into-a-colmap-rig-and-gaussian-splat summary names 'spz'
