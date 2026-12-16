# Generate procedural SDFormat model datasets with Blender Geometry Nodes

Method · `method:generate-procedural-sdformat-model-datasets-with-blender-geometry-nodes`

Drive Geometry Nodes random seeds from a Blender Python script to make many model variants and export each as an SDFormat model with visual and collision meshes in Fuel layout for robot simulation.

- Source: https://github.com/gazebosim/gz-sim/blob/58998e57569678757b1c6e60508ca3946c42c76c/examples/scripts/blender/procedural_dataset_generator.py
- First published 2020-04-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/gazebosim/gz-sim)
- Also called: Gazebo models from Blender, SDF export, procedural robot assets, synthetic simulation dataset

## When to use

A simulator or perception model needs many varied 3D objects or environments.

## Decide

Vary seeds and exposed parameters of a node setup rather than hand-modelling variants; export simplified collision geometry alongside visuals.

## Inputs

A .blend with a Geometry Nodes modifier; seed range; export folder.

## Method

Run Blender headless with the generator script; for each seed set the modifier input, apply, export visual and collision meshes plus model.config and model.sdf into a Fuel-style folder; optionally distort meshes for more variety; load the set in a world file.

## Expected artifact

A folder of SDFormat models ready to spawn in Gazebo.

## Check

Spawn several variants in a headless server, step it and check they rest without interpenetration; confirm mesh paths resolve.

## Failure clue

Collision mesh as dense as visual mesh (slow physics), broken relative mesh URIs, identical variants from an unwired seed.

## Provenance

gazebosim/gz-sim examples/scripts/blender/procedural_dataset_generator.py; tutorials/blender_procedural_datasets.md

## Links

- part of [Gazebo Sim](../repo/gazebosim--gz-sim.md) (`repo:gazebosim/gz-sim`): method:generate-procedural-sdformat-model-datasets-with-blender-geometry-nodes summary names 'robot simulation'
- requires [blender](../tool/blender.md) (`tool:blender`): method:generate-procedural-sdformat-model-datasets-with-blender-geometry-nodes method names 'blender'
- uses [SDFormat (Simulation Description Format)](../format/sdformat.md) (`format:sdformat`): method:generate-procedural-sdformat-model-datasets-with-blender-geometry-nodes summary names 'sdformat'
