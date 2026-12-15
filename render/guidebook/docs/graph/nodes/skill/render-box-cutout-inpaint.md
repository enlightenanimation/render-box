# render-box-cutout-inpaint

Render Box skill · `skill:render-box-cutout-inpaint`

Cut a subject out of a picture with image.cutout from a mask (made by image.remove_background or image.segment), and fill a masked hole with the lama-fp32 inpainting model in sandbox.run on Render Box. Load it before you need transparent cut-outs, clean plates with an object removed, or alpha you can measure.

- Source: skills/render-box-cutout-inpaint/SKILL.md

## Links

- uses [blender.check](../op/blender.check.md) (`op:blender.check`): skills/render-box-cutout-inpaint/lane-vfx.md:15 names blender.check
- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-box-cutout-inpaint/lane-vfx.md:15 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-cutout-inpaint/lane-vfx.md:15 names blender.render
- uses [crowd.run](../op/crowd.run.md) (`op:crowd.run`): skills/render-box-cutout-inpaint/lane-vfx.md:14 names crowd.run
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-cutout-inpaint/SKILL.md:102 names ffmpeg.run
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`): skills/render-box-cutout-inpaint/lane-vfx.md:25 names glsl.render
- uses [hair.batch](../op/hair.batch.md) (`op:hair.batch`): skills/render-box-cutout-inpaint/lane-vfx.md:13 names hair.batch
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:13 names human.build
- uses [image.cutout](../op/image.cutout.md) (`op:image.cutout`): skills/render-box-cutout-inpaint/SKILL.md:3 names image.cutout
- uses [image.detect](../op/image.detect.md) (`op:image.detect`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:37 names image.detect
- uses [image.geometry](../op/image.geometry.md) (`op:image.geometry`): skills/render-box-cutout-inpaint/lane-vfx.md:18 names image.geometry
- uses [image.inpaint](../op/image.inpaint.md) (`op:image.inpaint`): skills/render-box-cutout-inpaint/SKILL.md:26 names image.inpaint
- uses [image.lift_to_splat](../op/image.lift_to_splat.md) (`op:image.lift_to_splat`): skills/render-box-cutout-inpaint/lane-vfx.md:23 names image.lift_to_splat
- uses [image.remove_background](../op/image.remove_background.md) (`op:image.remove_background`): skills/render-box-cutout-inpaint/SKILL.md:3 names image.remove_background
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-box-cutout-inpaint/SKILL.md:3 names image.segment
- uses [measure.xray](../op/measure.xray.md) (`op:measure.xray`): skills/render-box-cutout-inpaint/lane-vfx.md:24 names measure.xray
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-cutout-inpaint/SKILL.md:66 names media.probe
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:13 names motion.retarget
- uses [particles.batch](../op/particles.batch.md) (`op:particles.batch`): skills/render-box-cutout-inpaint/lane-vfx.md:11 names particles.batch
- uses [physics.batch](../op/physics.batch.md) (`op:physics.batch`): skills/render-box-cutout-inpaint/lane-vfx.md:12 names physics.batch
- uses [physics.control](../op/physics.control.md) (`op:physics.control`): skills/render-box-cutout-inpaint/lane-vfx.md:12 names physics.control
- uses [physics.fit](../op/physics.fit.md) (`op:physics.fit`): skills/render-box-cutout-inpaint/lane-vfx.md:12 names physics.fit
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`): skills/render-box-cutout-inpaint/lane-vfx.md:12 names physics.measure
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-cutout-inpaint/lane-vfx.md:12 names physics.run
- uses [real2sim.fit_light](../op/real2sim.fit_light.md) (`op:real2sim.fit_light`): skills/render-box-cutout-inpaint/lane-vfx.md:24 names real2sim.fit_light
- uses [real2sim.fit_pose](../op/real2sim.fit_pose.md) (`op:real2sim.fit_pose`): skills/render-box-cutout-inpaint/lane-vfx.md:24 names real2sim.fit_pose
- uses [real2sim.reconstruct](../op/real2sim.reconstruct.md) (`op:real2sim.reconstruct`): skills/render-box-cutout-inpaint/lane-vfx.md:24 names real2sim.reconstruct
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-cutout-inpaint/SKILL.md:3 names sandbox.run
- uses [splat.train](../op/splat.train.md) (`op:splat.train`): skills/render-box-cutout-inpaint/lane-vfx.md:23 names splat.train
- uses [video.alpha](../op/video.alpha.md) (`op:video.alpha`): skills/render-box-cutout-inpaint/SKILL.md:27 names video.alpha
- uses [video.camera_solve](../op/video.camera_solve.md) (`op:video.camera_solve`): skills/render-box-cutout-inpaint/lane-vfx.md:16 names video.camera_solve
- uses [video.depth](../op/video.depth.md) (`op:video.depth`): skills/render-box-cutout-inpaint/lane-vfx.md:18 names video.depth
- uses [video.face_replace](../op/video.face_replace.md) (`op:video.face_replace`): skills/render-box-cutout-inpaint/SKILL.md:80 names video.face_replace
- uses [video.face_swap](../op/video.face_swap.md) (`op:video.face_swap`): skills/render-box-cutout-inpaint/SKILL.md:79 names video.face_swap
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): skills/render-box-cutout-inpaint/lane-vfx.md:20 names video.grade_match
- uses [video.hand_check](../op/video.hand_check.md) (`op:video.hand_check`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:14 names video.hand_check
- uses [video.hand_repair](../op/video.hand_repair.md) (`op:video.hand_repair`): skills/render-box-cutout-inpaint/SKILL.md:79 names video.hand_repair
- uses [video.inpaint](../op/video.inpaint.md) (`op:video.inpaint`): skills/render-box-cutout-inpaint/SKILL.md:28 names video.inpaint
- uses [video.interpolate](../op/video.interpolate.md) (`op:video.interpolate`): skills/render-box-cutout-inpaint/lane-vfx.md:22 names video.interpolate
- uses [video.mocap](../op/video.mocap.md) (`op:video.mocap`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:12 names video.mocap
- uses [video.planar_track](../op/video.planar_track.md) (`op:video.planar_track`): skills/render-box-cutout-inpaint/lane-vfx.md:34 names video.planar_track
- uses [video.pose_track](../op/video.pose_track.md) (`op:video.pose_track`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:11 names video.pose_track
- uses [video.relight](../op/video.relight.md) (`op:video.relight`): skills/render-box-cutout-inpaint/lane-vfx.md:19 names video.relight
- uses [video.remove_background](../op/video.remove_background.md) (`op:video.remove_background`): skills/render-box-cutout-inpaint/SKILL.md:27 names video.remove_background
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-cutout-inpaint/SKILL.md:74 names video.segment
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-cutout-inpaint/lane-vfx.md:25 names web.capture
- uses [alicevision](../tool/alicevision.md) (`tool:alicevision`): skills/render-box-cutout-inpaint/lane-vfx.md:16 names alicevision
- uses [birefnet-general](../tool/birefnet-general.md) (`tool:birefnet-general`): skills/render-box-cutout-inpaint/SKILL.md:32 names birefnet-general
- uses [birefnet-general-lite](../tool/birefnet-general-lite.md) (`tool:birefnet-general-lite`): skills/render-box-cutout-inpaint/SKILL.md:33 names birefnet-general-lite
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:27 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-cutout-inpaint/SKILL.md:36 names boxes
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-cutout-inpaint/lane-vfx.md:26 names ffmpeg
- uses [geocalib](../tool/geocalib.md) (`tool:geocalib`): skills/render-box-cutout-inpaint/lane-vfx.md:53 names geocalib
- uses [hand_landmarker.task](../tool/hand-landmarker-task.md) (`tool:hand-landmarker-task`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:14 names Hand Landmarker
- uses [kornia](../tool/kornia.md) (`tool:kornia`): skills/render-box-cutout-inpaint/lane-vfx.md:47 names kornia
- uses [lama-fp32](../tool/lama-fp32.md) (`tool:lama-fp32`): skills/render-box-cutout-inpaint/SKILL.md:3 names lama-fp32
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:11 names MediaPipe
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-box-cutout-inpaint/lane-vfx.md:12 names mujoco
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-cutout-inpaint/SKILL.md:59 names numpy
- uses [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:35 names ONNX Runtime
- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): skills/render-box-cutout-inpaint/lane-vfx.md:37 names OpenColorIO
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-box-cutout-inpaint/lane-vfx.md:34 names OpenCV
- uses [openexr](../tool/openexr.md) (`tool:openexr`): skills/render-box-cutout-inpaint/lane-vfx.md:47 names openexr
- uses [openimageio](../tool/openimageio.md) (`tool:openimageio`): skills/render-box-cutout-inpaint/lane-vfx.md:37 names OpenImageIO
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-cutout-inpaint/SKILL.md:59 names Pillow
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-cutout-inpaint/lane-vfx.md:34 names pin
- uses [poselib](../tool/poselib.md) (`tool:poselib`): skills/render-box-cutout-inpaint/lane-vfx.md:47 names poselib
- uses [postprocessing](../tool/postprocessing.md) (`tool:postprocessing`): skills/render-box-cutout-inpaint/lane-vfx.md:44 names postprocessing
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-cutout-inpaint/portrait_pack.md:15 names python3
- uses [rembg](../tool/rembg.md) (`tool:rembg`): skills/render-box-cutout-inpaint/SKILL.md:90 names rembg
- uses [rembg-isnet-general-use](../tool/rembg-isnet-general-use.md) (`tool:rembg-isnet-general-use`): skills/render-box-cutout-inpaint/SKILL.md:33 names isnet-general-use
- uses [rembg-u2net](../tool/rembg-u2net.md) (`tool:rembg-u2net`): skills/render-box-cutout-inpaint/SKILL.md:33 names u2net
- uses [rtmlib](../tool/rtmlib.md) (`tool:rtmlib`): skills/render-box-cutout-inpaint/lane-finger-and-hand-fix.md:23 names rtmlib
- uses [sam2.1-hiera-small](../tool/sam2-1-hiera-small.md) (`tool:sam2-1-hiera-small`): skills/render-box-cutout-inpaint/SKILL.md:37 names SAM 2.1
- uses [sea-raft-code](../tool/sea-raft-code.md) (`tool:sea-raft-code`): skills/render-box-cutout-inpaint/lane-vfx.md:46 names SEA-RAFT
- uses [sea-raft-m-spring](../tool/sea-raft-m-spring.md) (`tool:sea-raft-m-spring`): skills/render-box-cutout-inpaint/lane-vfx.md:46 names SEA-RAFT
- uses [spark](../tool/spark.md) (`tool:spark`): skills/render-box-cutout-inpaint/lane-vfx.md:58 names spark
- uses [three](../tool/three.md) (`tool:three`): skills/render-box-cutout-inpaint/lane-vfx.md:44 names three.js
