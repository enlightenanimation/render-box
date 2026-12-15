# Script a contact simulation with the ppf Python frontend

Method · `method:script-a-contact-simulation-with-the-ppf-python-frontend`

Build cloth, shell, rod and solid scenes in Python (meshes, assets, placement, pins, contact gap, friction), compile, run headless and export frames.

- Source: https://github.com/st-tech/ppf-contact-solver/blob/810a41b9317b648da608dc812c8fbf0e4848258e/README.md
- Licence: Apache-2.0
- First published 2024-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/st-tech/ppf-contact-solver)
- Also called: IPC-style contact, cloth simulation, codimensional simulation, ppf contact solver
- 'cloth simulation' also names, in rank order: `skill:render-box-simulation-study`, `system:cloth-rope-and-thin-shells`, `op:cloth.sim`, `method:simulate-cloth-and-rods-headless-with-pypbd`
- 'ppf contact solver' also names, in rank order: `repo:st-tech/ppf-contact-solver`

## When to use

A shot or dataset needs penetration-free cloth, yarn, shells or stacked solids.

## Decide

Use the notebook frontend for scripted scenes; set contact gap and friction per object; pin static colliders.

## Inputs

Meshes (triangle or tetrahedral), placements, material parameters, pins and motion.

## Method

Create an app, build or load meshes, add them as named assets, place them in a scene with transforms and parameters, build and report the scene, preview, create a session, run, then export or render results.

## Expected artifact

Per-frame meshes of the simulated scene.

## Check

The build report shows no initial intersections; inspect frames for penetration and stability.

## Failure clue

Scenes that start intersecting are refused; very small contact gaps slow the solve.

## Provenance

st-tech/ppf-contact-solver examples/*.ipynb, examples/headless.py

## Links

- part of [ppf-contact-solver](../repo/st-tech--ppf-contact-solver.md) (`repo:st-tech/ppf-contact-solver`): method:script-a-contact-simulation-with-the-ppf-python-frontend provenance names 'st tech ppf contact solver'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [blender](../tool/blender.md) (`tool:blender`): read in st-tech/ppf-contact-solver at fff9f5a0b399: blender_addon/presets/materials.toml names 'blender'

## Linked from

- [Reject initially intersecting contact scenes](../verifier/reject-initially-intersecting-contact-scenes.md) (`verifier:reject-initially-intersecting-contact-scenes`) verifies this
