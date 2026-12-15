# render-box-glsl

Render Box skill · `skill:render-box-glsl`

Write a GLSL ES 3.00 fragment shader for glsl.render on Render Box (sky, water, fire, haze, light and procedural surface layers), with seekable time, exact loops and checks for NaNs, determinism and seams; load it before writing any shader for a shot.

- Source: skills/render-box-glsl/SKILL.md

## Links

- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-box-glsl/lane-procedural-graphics.md:16 names face.from_audio
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-glsl/SKILL.md:87 names ffmpeg.run
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`): skills/render-box-glsl/SKILL.md:3 names glsl.render
- uses [graphviz.render](../op/graphviz.render.md) (`op:graphviz.render`): skills/render-box-glsl/lane-procedural-graphics.md:21 names graphviz.render
- uses [image.pixel_clean](../op/image.pixel_clean.md) (`op:image.pixel_clean`): skills/render-box-glsl/lane-procedural-graphics.md:17 names image.pixel_clean
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-box-glsl/field-notes.md:16 names image.sheet
- uses [interactive.play](../op/interactive.play.md) (`op:interactive.play`): skills/render-box-glsl/lane-procedural-graphics.md:19 names interactive.play
- uses [lottie.render](../op/lottie.render.md) (`op:lottie.render`): skills/render-box-glsl/lane-procedural-graphics.md:14 names lottie.render
- uses [manim.render](../op/manim.render.md) (`op:manim.render`): skills/render-box-glsl/lane-procedural-graphics.md:15 names manim.render
- uses [mermaid.render](../op/mermaid.render.md) (`op:mermaid.render`): skills/render-box-glsl/lane-procedural-graphics.md:21 names mermaid.render
- uses [puppet.render](../op/puppet.render.md) (`op:puppet.render`): skills/render-box-glsl/lane-procedural-graphics.md:16 names puppet.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-glsl/SKILL.md:74 names sandbox.run
- uses [sprite.pack](../op/sprite.pack.md) (`op:sprite.pack`): skills/render-box-glsl/lane-procedural-graphics.md:29 names sprite.pack
- uses [svg.render](../op/svg.render.md) (`op:svg.render`): skills/render-box-glsl/lane-procedural-graphics.md:13 names svg.render
- uses [svg.trace](../op/svg.trace.md) (`op:svg.trace`): skills/render-box-glsl/lane-procedural-graphics.md:13 names svg.trace
- uses [typst.compile](../op/typst.compile.md) (`op:typst.compile`): skills/render-box-glsl/lane-procedural-graphics.md:21 names typst.compile
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-glsl/field-notes.md:16 names web.capture
- uses [web.snapshot](../op/web.snapshot.md) (`op:web.snapshot`): skills/render-box-glsl/field-notes.md:16 names web.snapshot
- uses [babylonjs](../tool/babylonjs.md) (`tool:babylonjs`): skills/render-box-glsl/lane-procedural-graphics.md:11 names Babylon.js
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-glsl/SKILL.md:108 names Blender
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): skills/render-box-glsl/lane-procedural-graphics.md:11 names Chrome
- uses [d3](../tool/d3.md) (`tool:d3`): skills/render-box-glsl/lane-procedural-graphics.md:11 names d3
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-glsl/lane-procedural-graphics.md:20 names ffmpeg
- uses [glslang](../tool/glslang.md) (`tool:glslang`): skills/render-box-glsl/SKILL.md:9 names glslang
- uses [godot](../tool/godot.md) (`tool:godot`): skills/render-box-glsl/lane-procedural-graphics.md:19 names godot
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): skills/render-box-glsl/lane-procedural-graphics.md:11 names HyperFrames
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): skills/render-box-glsl/SKILL.md:108 names Lottie
- uses [manim](../tool/manim.md) (`tool:manim`): skills/render-box-glsl/lane-procedural-graphics.md:15 names Manim
- uses [msdfgen](../tool/msdfgen.md) (`tool:msdfgen`): skills/render-box-glsl/lane-procedural-graphics.md:47 names msdfgen
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-glsl/lane-procedural-graphics.md:20 names numpy
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): skills/render-box-glsl/lane-procedural-graphics.md:20 names OpenCV
- uses [opentype.js](../tool/opentype-js.md) (`tool:opentype-js`): skills/render-box-glsl/lane-procedural-graphics.md:36 names opentype.js
- uses [p5](../tool/p5.md) (`tool:p5`): skills/render-box-glsl/lane-procedural-graphics.md:11 names p5.js
- uses [picosvg](../tool/picosvg.md) (`tool:picosvg`): skills/render-box-glsl/lane-procedural-graphics.md:44 names picosvg
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-glsl/lane-procedural-graphics.md:20 names Pillow
- uses [pmtiles](../tool/pmtiles.md) (`tool:pmtiles`): skills/render-box-glsl/lane-procedural-graphics.md:43 names pmtiles
- uses [pmtiles-js](../tool/pmtiles-js.md) (`tool:pmtiles-js`): skills/render-box-glsl/lane-procedural-graphics.md:43 names PMTiles
- uses [resvg](../tool/resvg.md) (`tool:resvg`): skills/render-box-glsl/lane-procedural-graphics.md:13 names resvg
- uses [rhubarb](../tool/rhubarb.md) (`tool:rhubarb`): skills/render-box-glsl/lane-procedural-graphics.md:31 names Rhubarb
- uses [skia-pathops](../tool/skia-pathops.md) (`tool:skia-pathops`): skills/render-box-glsl/lane-procedural-graphics.md:44 names skia-pathops
- uses [svg2roughjs](../tool/svg2roughjs.md) (`tool:svg2roughjs`): skills/render-box-glsl/lane-procedural-graphics.md:48 names svg2roughjs
- uses [svgpathtools](../tool/svgpathtools.md) (`tool:svgpathtools`): skills/render-box-glsl/lane-procedural-graphics.md:44 names svgpathtools
- uses [svgwrite](../tool/svgwrite.md) (`tool:svgwrite`): skills/render-box-glsl/lane-procedural-graphics.md:44 names svgwrite
- uses [three](../tool/three.md) (`tool:three`): skills/render-box-glsl/lane-procedural-graphics.md:11 names three.js
- uses [vizzu](../tool/vizzu.md) (`tool:vizzu`): skills/render-box-glsl/lane-procedural-graphics.md:38 names vizzu
- uses [vtracer](../tool/vtracer.md) (`tool:vtracer`): skills/render-box-glsl/lane-procedural-graphics.md:13 names vtracer
