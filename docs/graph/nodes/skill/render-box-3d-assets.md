# render-box-3d-assets

Render Box skill · `skill:render-box-3d-assets`

Prepare MuJoCo collision hulls and Gaussian splats from depth or solved views. Convert, shrink, validate and build 3D models on Render Box with sandbox.run (trimesh, assimp, glTF Transform with gltf-validator, meshoptimizer and draco3dgltf, gltfpack, usd-core, kiln, and MVE with mvs-texturing for models built from photos). Load it when a person gives you an OBJ, glTF, GLB or USD file to convert, make smaller or check, or asks for a model made from photographs.

- Source: skills/render-box-3d-assets/SKILL.md

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-3d-assets/SKILL.md:78 names blender.render
- uses [cad.build](../op/cad.build.md) (`op:cad.build`): skills/render-box-3d-assets/SKILL.md:46 names cad.build
- uses [image.geometry](../op/image.geometry.md) (`op:image.geometry`): skills/render-box-3d-assets/SKILL.md:69 names image.geometry
- uses [image.lift_to_splat](../op/image.lift_to_splat.md) (`op:image.lift_to_splat`): skills/render-box-3d-assets/SKILL.md:69 names image.lift_to_splat
- uses [mesh.collision](../op/mesh.collision.md) (`op:mesh.collision`): skills/render-box-3d-assets/SKILL.md:61 names mesh.collision
- uses [model.preview](../op/model.preview.md) (`op:model.preview`): skills/render-box-3d-assets/SKILL.md:46 names model.preview
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-3d-assets/SKILL.md:3 names sandbox.run
- uses [splat.animate](../op/splat.animate.md) (`op:splat.animate`): skills/render-box-3d-assets/SKILL.md:82 names splat.animate
- uses [splat.camera_path](../op/splat.camera_path.md) (`op:splat.camera_path`): skills/render-box-3d-assets/SKILL.md:79 names splat.camera_path
- uses [splat.proxy](../op/splat.proxy.md) (`op:splat.proxy`): skills/render-box-3d-assets/SKILL.md:83 names splat.proxy
- uses [splat.train](../op/splat.train.md) (`op:splat.train`): skills/render-box-3d-assets/SKILL.md:73 names splat.train
- uses [video.camera_solve](../op/video.camera_solve.md) (`op:video.camera_solve`): skills/render-box-3d-assets/SKILL.md:73 names video.camera_solve
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-3d-assets/SKILL.md:9 names web.capture
- uses [assimp](../tool/assimp.md) (`tool:assimp`): skills/render-box-3d-assets/SKILL.md:3 names assimp
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-3d-assets/SKILL.md:23 names Blender
- uses [build123d](../tool/build123d.md) (`tool:build123d`): skills/render-box-3d-assets/SKILL.md:48 names build123d
- uses [cadquery-ocp-novtk](../tool/cadquery-ocp-novtk.md) (`tool:cadquery-ocp-novtk`): skills/render-box-3d-assets/SKILL.md:121 names cadquery-ocp-novtk
- uses [coacd](../tool/coacd.md) (`tool:coacd`): skills/render-box-3d-assets/SKILL.md:121 names coacd
- uses [draco3dgltf](../tool/draco3dgltf.md) (`tool:draco3dgltf`): skills/render-box-3d-assets/SKILL.md:3 names draco3dgltf
- uses [f3d](../tool/f3d.md) (`tool:f3d`): skills/render-box-3d-assets/SKILL.md:50 names f3d
- uses [gltf-transform](../tool/gltf-transform.md) (`tool:gltf-transform`): skills/render-box-3d-assets/SKILL.md:3 names glTF Transform
- uses [gltf-validator](../tool/gltf-validator.md) (`tool:gltf-validator`): skills/render-box-3d-assets/SKILL.md:3 names gltf-validator
- uses [gltfpack](../tool/gltfpack.md) (`tool:gltfpack`): skills/render-box-3d-assets/SKILL.md:3 names gltfpack
- uses [kiln](../tool/kiln.md) (`tool:kiln`): skills/render-box-3d-assets/SKILL.md:3 names kiln
- uses [libtbb12](../tool/libtbb12.md) (`tool:libtbb12`): skills/render-box-3d-assets/SKILL.md:26 names libtbb12
- uses [manifold3d](../tool/manifold3d.md) (`tool:manifold3d`): skills/render-box-3d-assets/SKILL.md:121 names manifold3d
- uses [meshoptimizer](../tool/meshoptimizer.md) (`tool:meshoptimizer`): skills/render-box-3d-assets/SKILL.md:3 names meshoptimizer
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-box-3d-assets/SKILL.md:3 names mujoco
- uses [mve](../tool/mve.md) (`tool:mve`): skills/render-box-3d-assets/SKILL.md:3 names mve
- uses [mvs-texturing](../tool/mvs-texturing.md) (`tool:mvs-texturing`): skills/render-box-3d-assets/SKILL.md:3 names mvs-texturing
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-3d-assets/SKILL.md:19 names numpy
- uses [rtree](../tool/rtree.md) (`tool:rtree`): skills/render-box-3d-assets/SKILL.md:121 names rtree
- uses [three](../tool/three.md) (`tool:three`): skills/render-box-3d-assets/SKILL.md:110 names three.js
- uses [trimesh](../tool/trimesh.md) (`tool:trimesh`): skills/render-box-3d-assets/SKILL.md:3 names trimesh
- uses [usd-core](../tool/usd-core.md) (`tool:usd-core`): skills/render-box-3d-assets/SKILL.md:3 names usd-core

## Linked from

- [3D animated film pipeline](../pipeline/animated-3d-film.md) (`pipeline:animated-3d-film`) uses this
- [Product visualisation pipeline](../pipeline/product-viz.md) (`pipeline:product-viz`) uses this
- [Stop motion pipeline](../pipeline/stop-motion.md) (`pipeline:stop-motion`) uses this
