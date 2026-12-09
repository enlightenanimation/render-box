# Simulate folding with bar and hinge constraints

Method · `method:simulate-folding-with-bar-and-hinge-constraints`

Fold a crease pattern in 3D by modelling paper as triangulated bars with face and crease hinge stiffness, stepping fold angles toward targets.

- Also called: bar and hinge, fold simulation, origami simulator

## When to use

A pattern must be seen folding in 3D.

## Decide

Stiff faces, soft creases; ramp target angle.

## Inputs

Triangulated pattern, M/V targets.

## Method

Build bar, face-hinge and crease-hinge constraints; integrate with damping; ramp fold percentage; export meshes.

## Expected artifact

Folded mesh sequence.

## Check

Edge length strain stays small.

## Failure clue

Faces stretching when crease stiffness too high.

## Provenance

github.com/zhubryan/foldforge notebooks/M1_simulator.ipynb

## Links

- alternative to [OrigamiSimulator](../repo/amandaghassaei--origamisimulator.md) (`repo:amandaghassaei/origamisimulator`): numpy reimplementation in a notebook
- part of [FoldForge](../repo/zhubryan--foldforge.md) (`repo:zhubryan/foldforge`)
