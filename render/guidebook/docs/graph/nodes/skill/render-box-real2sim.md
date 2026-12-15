# render-box-real2sim

Render Box skill · `skill:render-box-real2sim`

Turn a filmed room into a metric Blender world and keep the model honest against the film on Render Box (real2sim.reconstruct, measure.xray, real2sim.fit_pose, real2sim.fit_light, blender.render passes). Load it before rebuilding a real space, matching a product or prop to its footage, or relighting a model to a plate.

- Source: skills/render-box-real2sim/SKILL.md

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-real2sim/SKILL.md:3 names blender.render
- uses [image.geometry](../op/image.geometry.md) (`op:image.geometry`): skills/render-box-real2sim/SKILL.md:21 names image.geometry
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-box-real2sim/SKILL.md:22 names image.segment
- uses [measure.xray](../op/measure.xray.md) (`op:measure.xray`): skills/render-box-real2sim/SKILL.md:3 names measure.xray
- uses [real2sim.fit_light](../op/real2sim.fit_light.md) (`op:real2sim.fit_light`): skills/render-box-real2sim/SKILL.md:3 names real2sim.fit_light
- uses [real2sim.fit_pose](../op/real2sim.fit_pose.md) (`op:real2sim.fit_pose`): skills/render-box-real2sim/SKILL.md:3 names real2sim.fit_pose
- uses [real2sim.reconstruct](../op/real2sim.reconstruct.md) (`op:real2sim.reconstruct`): skills/render-box-real2sim/SKILL.md:3 names real2sim.reconstruct
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-real2sim/SKILL.md:97 names sandbox.run
- uses [video.camera_solve](../op/video.camera_solve.md) (`op:video.camera_solve`): skills/render-box-real2sim/SKILL.md:18 names video.camera_solve
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-real2sim/SKILL.md:23 names video.segment
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-real2sim/SKILL.md:3 names Blender
- uses [open3d](../tool/open3d.md) (`tool:open3d`): skills/render-box-real2sim/SKILL.md:93 names open3d
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-box-real2sim/SKILL.md:76 names OpenCV
- uses [scikit-learn](../tool/scikit-learn.md) (`tool:scikit-learn`): skills/render-box-real2sim/SKILL.md:93 names scikit-learn
- uses [scipy](../tool/scipy.md) (`tool:scipy`): skills/render-box-real2sim/SKILL.md:93 names scipy
