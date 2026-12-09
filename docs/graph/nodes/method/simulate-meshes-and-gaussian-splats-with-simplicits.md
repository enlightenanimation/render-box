# Simulate meshes and Gaussian splats with Simplicits

Method · `method:simulate-meshes-and-gaussian-splats-with-simplicits`

Simulate elastic objects of any representation (mesh, splats, 3DGRUT) by sampling points, training a small skinning field, and stepping a reduced simulator, optionally coupled to Newton rigid bodies or MPM.

- Source: https://github.com/NVIDIAGameWorks/kaolin
- Also called: mesh-free simulation, simplicits, soft body, splat physics

## When to use

You want a reconstructed or generated object to deform physically without meshing it for FEM.

## Decide

Use Simplicits when the object is not simulation-ready; couple to rigid or MPM solvers for interaction.

## Inputs

Object as points or splats, material stiffness and density, scene colliders.

## Method

Sample interior points; set material parameters; train the skinning weights; set gravity, floor and collisions; step; apply the deformation back to the splats or mesh for rendering.

## Expected artifact

A deforming object and rendered frames.

## Check

Drop test: settles on the floor without explosion; volume roughly kept.

## Failure clue

Too-soft material collapses; untrained weights give rigid motion.

## Provenance

NVIDIAGameWorks/kaolin examples/tutorial/physics/*.ipynb

## Links

- part of [Kaolin](../repo/nvidiagameworks--kaolin.md) (`repo:nvidiagameworks/kaolin`)
- requires [Newton physics engine](../tool/newton.md) (`tool:newton`)
- uses [Gaussian splat PLY](../format/gaussian-ply.md) (`format:gaussian-ply`)
