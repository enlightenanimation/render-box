# Render GLB previews headless with a CPU software rasterizer

Method · `method:render-glb-previews-with-a-cpu-software-rasterizer`

Render a static or skinned GLB to PNG, animated PNG or terminal blocks with a pure-JavaScript rasterizer that needs no GPU, WebGL or browser, so thumbnails, turntables and clip frames run in CI and sandboxes.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/render/plugins/three-ws-render/skills/render-an-avatar/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: glb thumbnail, no gpu render, software render, turntable
- 'turntable' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`, `method:build-a-360-sprite-turntable-from-one-front-view`, `method:build-bpy-scenes-headless-and-export-gltf-before-rendering`

## When to use

A thumbnail, turntable or animation frame of a GLB is needed where no GPU or browser exists.

## Decide

Software rasterizer for previews and checks; a real engine for final-quality frames.

## Inputs

GLB path or URL; optional clip or retarget source; framing preset.

## Method

Load the model, choose focus (full, bust, head) and light preset, set yaw/pitch or spin degrees and frame count, render frames, encode APNG or print to the terminal.

## Expected artifact

PNG or APNG preview, or terminal frames.

## Check

Frame count and size match the request; the clip visibly plays.

## Failure clue

A static pose across frames means the clip name did not resolve.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/render/plugins/three-ws-render/skills/render-an-avatar/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:render-glb-previews-with-a-cpu-software-rasterizer provenance names 'nirholas three ws'
- uses [APNG](../format/apng.md) (`format:apng`): method:render-glb-previews-with-a-cpu-software-rasterizer method names 'apng'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:render-glb-previews-with-a-cpu-software-rasterizer summary names 'glb'
