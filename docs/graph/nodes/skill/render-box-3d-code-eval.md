# render-box-3d-code-eval

Render Box skill · `skill:render-box-3d-code-eval`

Score any LLM-written 3D program (build123d CAD, Blender Python, a mesh-writing script) against a reference shape on Render Box - run it, check it executed, measure six silhouettes and the Chamfer distance with measure.mesh_match, and keep every run in a world. Use when a model writes 3D as code and you need one reward for it.

- Source: skills/render-box-3d-code-eval/SKILL.md

## Links

- uses [cad.build](../op/cad.build.md) (`op:cad.build`): skills/render-box-3d-code-eval/SKILL.md:17 names cad.build
- uses [measure.mesh_match](../op/measure.mesh_match.md) (`op:measure.mesh_match`): skills/render-box-3d-code-eval/SKILL.md:3 names measure.mesh_match
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-3d-code-eval/SKILL.md:18 names sandbox.run
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-3d-code-eval/SKILL.md:3 names Blender
- uses [build123d](../tool/build123d.md) (`tool:build123d`): skills/render-box-3d-code-eval/SKILL.md:3 names build123d
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-3d-code-eval/SKILL.md:19 names numpy
- uses [trimesh](../tool/trimesh.md) (`tool:trimesh`): skills/render-box-3d-code-eval/SKILL.md:19 names trimesh
