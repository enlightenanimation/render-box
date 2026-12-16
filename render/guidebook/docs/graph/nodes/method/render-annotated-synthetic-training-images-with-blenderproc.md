# Render annotated synthetic training images with BlenderProc

Method · `method:render-annotated-synthetic-training-images-with-blenderproc`

Script a Blender scene in Python with BlenderProc: load objects, randomise poses, materials, lights and cameras, render RGB with depth, normals and segmentation, and write a dataset format (COCO, BOP, HDF5).

- Source: https://github.com/dlr-rm/blenderproc/blob/76bd8b82ee19489843578ff045298642197bf883/change_log.md
- First published 2019-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/DLR-RM/BlenderProc)
- Also called: BOP rendering, domain randomization, segmentation masks, synthetic data
- 'domain randomization' also names, in rank order: `skill:render-box-sim-to-real-preparation`, `method:randomize-a-sim-task-with-event-modes-and-success-driven-adr`
- 'synthetic data' also names, in rank order: `skill:render-box-synthetic-dataset-with-labels`, `method:generate-labeled-synthetic-datasets-from-a-recipe`

## When to use

A vision model needs labelled images (pose, masks, depth) that are costly to capture.

## Decide

Randomise what the model must be invariant to; keep labels exact by rendering them from the same scene.

## Inputs

3D models, texture or material sets, camera intrinsics, sampling ranges.

## Method

Initialise, load objects and set category ids, sample object poses with physics drop or surface sampling, sample lights and camera poses looking at the objects with visibility checks, enable depth, normals and segmentation outputs, render, and write with the chosen writer. Repeat runs for scale.

## Expected artifact

Images with aligned depth, normals, masks and annotation files.

## Check

Overlay masks and boxes on RGB for a sample; check annotation counts per image.

## Failure clue

Objects intersect or float (no physics settle); camera samples with the object out of frame.

## Provenance

DLR-RM/BlenderProc examples/basics and examples/datasets; docs/tutorials

## Links

- part of [BlenderProc](../repo/dlr-rm--blenderproc.md) (`repo:dlr-rm/blenderproc`): method:render-annotated-synthetic-training-images-with-blenderproc summary names 'blenderproc'
- uses [blender](../tool/blender.md) (`tool:blender`): method:render-annotated-synthetic-training-images-with-blenderproc summary names 'blender'
