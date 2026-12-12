# render-box-vision-measure

Render Box skill · `skill:render-box-vision-measure`

Use Render Box's CPU vision tools as measuring instruments with thresholds (MediaPipe pose, hands and face, Depth Anything V2 Small, YuNet and SFace, ByteTrack trackers, PySceneDetect, vmaf, OpenCV optical flow, Tesseract). Load it before any gate needs a number about a picture: acting and limb quality, identity, depth layers, cuts, camera moves, flicker or encode quality.

- Source: skills/render-box-vision-measure/SKILL.md

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-vision-measure/SKILL.md:46 names blender.render
- uses [manim.render](../op/manim.render.md) (`op:manim.render`): skills/render-box-vision-measure/SKILL.md:46 names manim.render
- uses [measure.layout](../op/measure.layout.md) (`op:measure.layout`): skills/render-box-vision-measure/SKILL.md:44 names measure.layout
- uses [measure.trace](../op/measure.trace.md) (`op:measure.trace`): skills/render-box-vision-measure/SKILL.md:44 names measure.trace
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-box-vision-measure/SKILL.md:37 names measure.visual
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-vision-measure/SKILL.md:17 names sandbox.run
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-box-vision-measure/SKILL.md:87 names video.frames
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-vision-measure/SKILL.md:115 names video.segment
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-vision-measure/SKILL.md:55 names web.capture
- uses [av](../tool/av.md) (`tool:av`): skills/render-box-vision-measure/SKILL.md:19 names PyAV
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-vision-measure/SKILL.md:48 names Blender
- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): skills/render-box-vision-measure/SKILL.md:3 names Depth Anything
- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): skills/render-box-vision-measure/SKILL.md:27 names Face Landmarker
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-vision-measure/SKILL.md:18 names ffmpeg
- uses [hand_landmarker.task](../tool/hand-landmarker-task.md) (`tool:hand-landmarker-task`): skills/render-box-vision-measure/SKILL.md:26 names Hand Landmarker
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): skills/render-box-vision-measure/SKILL.md:55 names HyperFrames
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-box-vision-measure/SKILL.md:3 names MediaPipe
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-box-vision-measure/SKILL.md:3 names OpenCV
- uses [opentimelineio](../tool/opentimelineio.md) (`tool:opentimelineio`): skills/render-box-vision-measure/SKILL.md:31 names OTIO
- uses [pose_landmarker_full.task](../tool/pose-landmarker-full-task.md) (`tool:pose-landmarker-full-task`): skills/render-box-vision-measure/SKILL.md:25 names Pose Landmarker
- uses [pose_landmarker_lite.task](../tool/pose-landmarker-lite-task.md) (`tool:pose-landmarker-lite-task`): skills/render-box-vision-measure/SKILL.md:25 names Pose Landmarker
- uses [scenedetect](../tool/scenedetect.md) (`tool:scenedetect`): skills/render-box-vision-measure/SKILL.md:3 names PySceneDetect
- uses [sface-2021dec](../tool/sface-2021dec.md) (`tool:sface-2021dec`): skills/render-box-vision-measure/SKILL.md:3 names SFace
- uses [tesseract-ocr](../tool/tesseract-ocr.md) (`tool:tesseract-ocr`): skills/render-box-vision-measure/SKILL.md:3 names Tesseract
- uses [trackers](../tool/trackers.md) (`tool:trackers`): skills/render-box-vision-measure/SKILL.md:30 names trackers
- uses [transformers](../tool/transformers.md) (`tool:transformers`): skills/render-box-vision-measure/SKILL.md:17 names transformers
- uses [vmaf](../tool/vmaf.md) (`tool:vmaf`): skills/render-box-vision-measure/SKILL.md:3 names vmaf
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): skills/render-box-vision-measure/SKILL.md:3 names YuNet
