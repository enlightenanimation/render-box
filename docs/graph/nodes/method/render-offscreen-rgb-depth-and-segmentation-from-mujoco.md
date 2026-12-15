# Render offscreen RGB, depth and segmentation from MuJoCo

Method · `method:render-offscreen-rgb-depth-and-segmentation-from-mujoco`

Headless camera rendering of a MuJoCo simulation for datasets and visual observations: pick the GL backend, size the offscreen buffer, choose camera, and read RGB, metric depth and segmentation masks.

- Source: https://github.com/google-deepmind/mujoco/blob/241af7b8080906ff837d2e710216ec79b7dcd407/doc/skills/rendering/SKILL.md
- First published 2021-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-deepmind/mujoco)
- Also called: MUJOCO_GL egl, depth map, mujoco renderer, offscreen render, segmentation mask
- 'depth map' also names, in rank order: `op:video.depth`

## When to use

A simulation must produce images on a server with no display.

## Decide

EGL on GPU servers, OSMesa as CPU fallback; set offwidth/offheight in the model to at least the requested size.

## Inputs

MJCF model with cameras; resolution; render options.

## Method

1) Set MUJOCO_GL before import. 2) Ensure visual global offwidth/offheight cover the size. 3) Create a Renderer, update_scene with a named/tracking/free camera and option flags. 4) Render RGB; enable depth rendering for metric depth; enable segmentation for object id/type masks. 5) Close the renderer.

## Expected artifact

RGB frames, depth arrays in metres, segmentation id maps.

## Check

Depth values match known distances; mask ids map to expected geoms.

## Failure clue

Black frames from missing GL context; buffer-too-small errors; depth read as normalized instead of metric.

## Provenance

google-deepmind/mujoco doc/skills/rendering/SKILL.md

## Links

- part of [mujoco](../repo/google-deepmind--mujoco.md) (`repo:google-deepmind/mujoco`): method:render-offscreen-rgb-depth-and-segmentation-from-mujoco summary names 'mujoco'
