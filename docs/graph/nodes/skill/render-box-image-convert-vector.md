# render-box-image-convert-vector

Render Box skill · `skill:render-box-image-convert-vector`

Convert, resize and blur images with image.convert (libvips), lay many pictures on one labelled sheet with image.sheet (Pillow), rasterise or convert SVG with svg.render (resvg, librsvg), and trace a raster to vectors with svg.trace (vtracer) on Render Box. Load it before you change an image format or size, make a thumbnail ladder, look at many frames at once, turn an SVG into PNG or PDF, or vectorise flat artwork.

- Source: skills/render-box-image-convert-vector/SKILL.md

## Links

- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-image-convert-vector/SKILL.md:99 names ffmpeg.run
- uses [font.bitmap](../op/font.bitmap.md) (`op:font.bitmap`): skills/render-box-image-convert-vector/SKILL.md:28 names font.bitmap
- uses [image.boil](../op/image.boil.md) (`op:image.boil`): skills/render-box-image-convert-vector/SKILL.md:24 names image.boil
- uses [image.convert](../op/image.convert.md) (`op:image.convert`): skills/render-box-image-convert-vector/SKILL.md:3 names image.convert
- uses [image.datamosh](../op/image.datamosh.md) (`op:image.datamosh`): skills/render-box-image-convert-vector/SKILL.md:25 names image.datamosh
- uses [image.dither](../op/image.dither.md) (`op:image.dither`): skills/render-box-image-convert-vector/SKILL.md:22 names image.dither
- uses [image.edit](../op/image.edit.md) (`op:image.edit`): skills/render-box-image-convert-vector/SKILL.md:74 names image.edit
- uses [image.hatch](../op/image.hatch.md) (`op:image.hatch`): skills/render-box-image-convert-vector/SKILL.md:23 names image.hatch
- uses [image.palette_lut](../op/image.palette_lut.md) (`op:image.palette_lut`): skills/render-box-image-convert-vector/SKILL.md:26 names image.palette_lut
- uses [image.pixel_clean](../op/image.pixel_clean.md) (`op:image.pixel_clean`): skills/render-box-image-convert-vector/SKILL.md:21 names image.pixel_clean
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-box-image-convert-vector/SKILL.md:3 names image.sheet
- uses [image.streamlines](../op/image.streamlines.md) (`op:image.streamlines`): skills/render-box-image-convert-vector/SKILL.md:31 names image.streamlines
- uses [image.torn_edge](../op/image.torn_edge.md) (`op:image.torn_edge`): skills/render-box-image-convert-vector/SKILL.md:32 names image.torn_edge
- uses [measure.grain](../op/measure.grain.md) (`op:measure.grain`): skills/render-box-image-convert-vector/SKILL.md:33 names measure.grain
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-image-convert-vector/SKILL.md:118 names media.probe
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-image-convert-vector/SKILL.md:123 names sandbox.run
- uses [sprite.pack](../op/sprite.pack.md) (`op:sprite.pack`): skills/render-box-image-convert-vector/SKILL.md:27 names sprite.pack
- uses [sprite.slices](../op/sprite.slices.md) (`op:sprite.slices`): skills/render-box-image-convert-vector/SKILL.md:30 names sprite.slices
- uses [sprite.tilemap](../op/sprite.tilemap.md) (`op:sprite.tilemap`): skills/render-box-image-convert-vector/SKILL.md:29 names sprite.tilemap
- uses [svg.morph](../op/svg.morph.md) (`op:svg.morph`): skills/render-box-image-convert-vector/SKILL.md:47 names svg.morph
- uses [svg.render](../op/svg.render.md) (`op:svg.render`): skills/render-box-image-convert-vector/SKILL.md:3 names svg.render
- uses [svg.simplify](../op/svg.simplify.md) (`op:svg.simplify`): skills/render-box-image-convert-vector/SKILL.md:19 names svg.simplify
- uses [svg.trace](../op/svg.trace.md) (`op:svg.trace`): skills/render-box-image-convert-vector/SKILL.md:3 names svg.trace
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-box-image-convert-vector/SKILL.md:99 names video.frames
- uses [absl-py](../tool/absl-py.md) (`tool:absl-py`): skills/render-box-image-convert-vector/SKILL.md:48 names absl-py
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-image-convert-vector/SKILL.md:118 names ffprobe
- uses [godot](../tool/godot.md) (`tool:godot`): skills/render-box-image-convert-vector/SKILL.md:27 names godot
- uses [imagemagick](../tool/imagemagick.md) (`tool:imagemagick`): skills/render-box-image-convert-vector/SKILL.md:147 names imagemagick
- uses [librsvg](../tool/librsvg.md) (`tool:librsvg`): skills/render-box-image-convert-vector/SKILL.md:3 names librsvg
- uses [libvips](../tool/libvips.md) (`tool:libvips`): skills/render-box-image-convert-vector/SKILL.md:3 names libvips
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): skills/render-box-image-convert-vector/SKILL.md:47 names Lottie
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-image-convert-vector/SKILL.md:125 names numpy
- uses [picosvg](../tool/picosvg.md) (`tool:picosvg`): skills/render-box-image-convert-vector/SKILL.md:48 names picosvg
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-image-convert-vector/SKILL.md:3 names Pillow
- uses [resvg](../tool/resvg.md) (`tool:resvg`): skills/render-box-image-convert-vector/SKILL.md:3 names resvg
- uses [resvg-js](../tool/resvg-js.md) (`tool:resvg-js`): skills/render-box-image-convert-vector/SKILL.md:147 names resvg-js
- uses [sharp](../tool/sharp.md) (`tool:sharp`): skills/render-box-image-convert-vector/SKILL.md:147 names sharp
- uses [sharp-libvips](../tool/sharp-libvips.md) (`tool:sharp-libvips`): skills/render-box-image-convert-vector/SKILL.md:147 names sharp-libvips
- uses [svgo](../tool/svgo.md) (`tool:svgo`): skills/render-box-image-convert-vector/SKILL.md:147 names svgo
- uses [vtracer](../tool/vtracer.md) (`tool:vtracer`): skills/render-box-image-convert-vector/SKILL.md:3 names vtracer
- uses [xprite-pixelate](../tool/xprite-pixelate.md) (`tool:xprite-pixelate`): skills/render-box-image-convert-vector/SKILL.md:147 names xprite-pixelate
