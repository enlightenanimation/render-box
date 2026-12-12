# render-box-cutout-inpaint

Render Box skill · `skill:render-box-cutout-inpaint`

Cut a subject out of a picture with image.cutout from a mask (made by image.remove_background or image.segment), and fill a masked hole with the lama-fp32 inpainting model in sandbox.run on Render Box. Load it before you need transparent cut-outs, clean plates with an object removed, or alpha you can measure.

- Source: skills/render-box-cutout-inpaint/SKILL.md

## Links

- uses [image.cutout](../op/image.cutout.md) (`op:image.cutout`): skills/render-box-cutout-inpaint/SKILL.md:3 names image.cutout
- uses [image.inpaint](../op/image.inpaint.md) (`op:image.inpaint`): skills/render-box-cutout-inpaint/SKILL.md:26 names image.inpaint
- uses [image.remove_background](../op/image.remove_background.md) (`op:image.remove_background`): skills/render-box-cutout-inpaint/SKILL.md:3 names image.remove_background
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-box-cutout-inpaint/SKILL.md:3 names image.segment
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-cutout-inpaint/SKILL.md:64 names media.probe
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-cutout-inpaint/SKILL.md:3 names sandbox.run
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): skills/render-box-cutout-inpaint/portrait_pack.md:7 names video.segment
- uses [birefnet-general](../tool/birefnet-general.md) (`tool:birefnet-general`): skills/render-box-cutout-inpaint/SKILL.md:30 names birefnet-general
- uses [birefnet-general-lite](../tool/birefnet-general-lite.md) (`tool:birefnet-general-lite`): skills/render-box-cutout-inpaint/SKILL.md:31 names birefnet-general-lite
- uses [lama-fp32](../tool/lama-fp32.md) (`tool:lama-fp32`): skills/render-box-cutout-inpaint/SKILL.md:3 names lama-fp32
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-cutout-inpaint/SKILL.md:57 names numpy
- uses [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`): skills/render-box-cutout-inpaint/portrait_pack.md:40 names ONNX Runtime
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-cutout-inpaint/SKILL.md:57 names Pillow
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-cutout-inpaint/portrait_pack.md:15 names python3
- uses [rembg](../tool/rembg.md) (`tool:rembg`): skills/render-box-cutout-inpaint/SKILL.md:81 names rembg
- uses [rembg-isnet-general-use](../tool/rembg-isnet-general-use.md) (`tool:rembg-isnet-general-use`): skills/render-box-cutout-inpaint/SKILL.md:31 names isnet-general-use
- uses [rembg-u2net](../tool/rembg-u2net.md) (`tool:rembg-u2net`): skills/render-box-cutout-inpaint/SKILL.md:31 names u2net
- uses [sam2.1-hiera-small](../tool/sam2-1-hiera-small.md) (`tool:sam2-1-hiera-small`): skills/render-box-cutout-inpaint/SKILL.md:35 names SAM 2.1
