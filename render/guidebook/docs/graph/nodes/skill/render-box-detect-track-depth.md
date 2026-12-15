# render-box-detect-track-depth

Render Box skill · `skill:render-box-detect-track-depth`

Find objects, follow one through a clip and measure relative depth on Render Box with sandbox.run (RF-DETR Small and Seg Small, the VitTrack tracker in OpenCV, Video Depth Anything Small, supervision). Load it when a person asks for boxes or masks of everyday objects, a tracked point on a moving subject, or a depth map of footage, after render-box-vision-measure and before you trust any of the three.

- Source: skills/render-box-detect-track-depth/SKILL.md

## Links

- uses [image.detect](../op/image.detect.md) (`op:image.detect`): skills/render-box-detect-track-depth/SKILL.md:19 names image.detect
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-box-detect-track-depth/SKILL.md:86 names image.segment
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-detect-track-depth/SKILL.md:3 names sandbox.run
- uses [video.corner_pin](../op/video.corner_pin.md) (`op:video.corner_pin`): skills/render-box-detect-track-depth/SKILL.md:56 names video.corner_pin
- uses [video.depth](../op/video.depth.md) (`op:video.depth`): skills/render-box-detect-track-depth/SKILL.md:15 names video.depth
- uses [video.planar_track](../op/video.planar_track.md) (`op:video.planar_track`): skills/render-box-detect-track-depth/SKILL.md:51 names video.planar_track
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-detect-track-depth/SKILL.md:16 names video.segment
- uses [alicevision](../tool/alicevision.md) (`tool:alicevision`): skills/render-box-detect-track-depth/SKILL.md:96 names alicevision
- uses [av](../tool/av.md) (`tool:av`): skills/render-box-detect-track-depth/SKILL.md:30 names PyAV
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-detect-track-depth/SKILL.md:3 names boxes
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-detect-track-depth/SKILL.md:40 names ffmpeg
- uses [grounding-dino-tiny](../tool/grounding-dino-tiny.md) (`tool:grounding-dino-tiny`): skills/render-box-detect-track-depth/SKILL.md:19 names Grounding DINO
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-box-detect-track-depth/SKILL.md:3 names OpenCV
- uses [opencv-python-headless](../tool/opencv-python-headless.md) (`tool:opencv-python-headless`): skills/render-box-detect-track-depth/SKILL.md:29 names opencv-python-headless
- uses [rf-detr-seg-small](../tool/rf-detr-seg-small.md) (`tool:rf-detr-seg-small`): skills/render-box-detect-track-depth/SKILL.md:26 names rf-detr-seg-small
- uses [rf-detr-small](../tool/rf-detr-small.md) (`tool:rf-detr-small`): skills/render-box-detect-track-depth/SKILL.md:26 names rf-detr-small
- uses [rfdetr](../tool/rfdetr.md) (`tool:rfdetr`): skills/render-box-detect-track-depth/SKILL.md:26 names rfdetr
- uses [supervision](../tool/supervision.md) (`tool:supervision`): skills/render-box-detect-track-depth/SKILL.md:30 names supervision
- uses [torch](../tool/torch.md) (`tool:torch`): skills/render-box-detect-track-depth/SKILL.md:31 names torch
- uses [torchvision](../tool/torchvision.md) (`tool:torchvision`): skills/render-box-detect-track-depth/SKILL.md:31 names torchvision
- uses [video-depth-anything-code](../tool/video-depth-anything-code.md) (`tool:video-depth-anything-code`): skills/render-box-detect-track-depth/SKILL.md:28 names video-depth-anything-code
- uses [video-depth-anything-small](../tool/video-depth-anything-small.md) (`tool:video-depth-anything-small`): skills/render-box-detect-track-depth/SKILL.md:3 names Video Depth Anything Small
- uses [vittrack-2023sep](../tool/vittrack-2023sep.md) (`tool:vittrack-2023sep`): skills/render-box-detect-track-depth/SKILL.md:27 names vittrack-2023sep
