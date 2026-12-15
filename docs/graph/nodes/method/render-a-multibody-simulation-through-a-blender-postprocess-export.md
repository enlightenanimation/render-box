# Render a multibody simulation through a Blender postprocess export

Method · `method:render-a-multibody-simulation-through-a-blender-postprocess-export`

Write each simulation frame's body poses and asset shapes to files, then import them into Blender with a launcher script to make a lit, cinematic render of the physics.

- Source: https://github.com/projectchrono/chrono/blob/70b583c698292a446f291f2e7d26dc0e83e04a61/src/demos/postprocess/demo_POST_blender.cpp
- First published 2013-09-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/projectchrono/chrono)
- Also called: chrono blender, postprocess render, simulation to blender

## When to use

A physics run (vehicles, granular, FEA) needs film-quality images rather than the debug viewer.

## Decide

Keep the solver headless and export per-frame state; do look development and rendering in Blender.

## Inputs

A Chrono system with visual assets; output folder.

## Method

1) Attach the Blender exporter to the system and choose what to export (assets, particles). 2) Run the simulation, writing per-frame state. 3) Open Blender with the provided import add-on/launcher to build the scene. 4) Set camera, lights, materials; render the frame range.

## Expected artifact

Per-frame export files and a Blender render.

## Check

Imported motion matches the simulation timeline.

## Failure clue

Missing assets because shapes were not marked for export.

## Provenance

projectchrono/chrono src/demos/postprocess/demo_POST_blender.cpp; src/demos/tools/

## Links

- part of [chrono](../repo/projectchrono--chrono.md) (`repo:projectchrono/chrono`): method:render-a-multibody-simulation-through-a-blender-postprocess-export inputs names 'chrono'
- requires [blender](../tool/blender.md) (`tool:blender`): method:render-a-multibody-simulation-through-a-blender-postprocess-export method names 'blender'
