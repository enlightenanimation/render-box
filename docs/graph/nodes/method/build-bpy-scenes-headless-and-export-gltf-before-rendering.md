# Build bpy scenes headless and export glTF before rendering

Method · `method:build-bpy-scenes-headless-and-export-gltf-before-rendering`

Script a Blender scene as Python run headless, publish tunable parameters, export the glTF first so a live viewer updates, then render a still and a turntable and write a report the verdict reads.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/blender/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: blender python headless, bpy script, gltf preview, turntable
- 'turntable' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`, `method:build-a-360-sprite-turntable-from-one-front-view`, `method:render-glb-previews-with-a-cpu-software-rasterizer`

## When to use

A request ends in a 3D model, a rendered shot or a glTF.

## Decide

Model in millimetres from a fresh scene; name objects for the outliner; export glb before any slow render.

## Inputs

Brief, dimensions, a pinned bpy module.

## Method

Start from an empty scene; build primitives, modifiers, materials; expose parameters with defaults, ranges and units; frame the camera; export out/model.glb; render a fast preview (Workbench) and a short turntable; write report.json; run the verdict.

## Expected artifact

out/model.glb, out/preview.png, out/turntable.mp4, out/report.json.

## Check

Verdict passes; object names and dimensions in the viewer match the brief.

## Failure clue

Unnamed objects, a stale glb, a render started before export so the viewer lags.

## Provenance

github.com/autonomous-ai/openharness store/agents/blender

## Links

- alternative to [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`): adds parameter publishing and a glTF-first live pane loop
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:build-bpy-scenes-headless-and-export-gltf-before-rendering provenance names 'autonomous ai openharness'
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): read in autonomous-ai/openharness at 3a347819fc7c: store/agents/blender/AGENTS.md names 'blender', which op:blender.render runs (tool:blender)
- uses [blender](../tool/blender.md) (`tool:blender`): method:build-bpy-scenes-headless-and-export-gltf-before-rendering summary names 'blender'
