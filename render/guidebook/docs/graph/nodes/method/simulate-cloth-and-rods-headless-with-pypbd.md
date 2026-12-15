# Simulate cloth, rods and rigid bodies headless with pyPBD

Method · `method:simulate-cloth-and-rods-headless-with-pypbd`

Build a position-based dynamics scene from Python (cloth grid, chains, elastic rods, rigid bodies, coupling), choose the constraint and bending model, step it without the viewer, and export particle positions per frame.

- Source: https://github.com/interactivecomputergraphics/positionbaseddynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/pyPBD/examples/rigid_body_cloth_coupling.py
- First published 2015-05-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/InteractiveComputerGraphics/PositionBasedDynamics)
- Also called: cloth simulation, position based dynamics, pypbd, xpbd
- 'cloth simulation' also names, in rank order: `skill:render-box-simulation-study`, `system:cloth-rope-and-thin-shells`, `op:cloth.sim`, `method:script-a-contact-simulation-with-the-ppf-python-frontend`
- 'xpbd' also names, in rank order: `repo:avianphysics/avian`

## When to use

A shot needs cloth, rope, chains or soft bodies that a model sets up as a program and an engine runs without a window.

## Decide

Pick the stretch model (distance, FEM triangle, strain, or XPBD distance) and bending model (dihedral, isometric, XPBD isometric) per material; pin particles by zero mass.

## Inputs

Mesh resolution and size, pinned vertices, stiffness or compliance, sub-steps, collision fields.

## Method

Create the simulation, add a regular triangle model or rod/rigid models, set zero mass on pinned particles, generate constraints of the chosen model, set sub-steps, then step in a loop and read particle positions each frame; skip the pygame/OpenGL viewer.

## Expected artifact

Per-frame vertex positions (or OBJ/PLY sequence) for rendering in Blender.

## Check

Energy and stretch stay bounded across steps; pinned vertices do not move; results stable when sub-steps double.

## Failure clue

Cloth stretches like rubber: PBD stiffness depends on iterations, so switch to XPBD with compliance; explosion: time step too large for the stiffness.

## Provenance

https://github.com/interactivecomputergraphics/positionbaseddynamics/tree/master/pyPBD/examples https://github.com/interactivecomputergraphics/positionbaseddynamics/tree/master/Demos

## Links

- part of [PositionBasedDynamics](../repo/interactivecomputergraphics--positionbaseddynamics.md) (`repo:interactivecomputergraphics/positionbaseddynamics`): method:simulate-cloth-and-rods-headless-with-pypbd provenance names 'interactivecomputergraphics positionbaseddynamics'
