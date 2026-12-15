# render-studio-assets-matte

Render Box skill · `skill:render-studio-assets-matte`

Build the film's 3D assets (props, machines, characters, rigs, face shapes) as named-part Blender scenes exported to GLB, and its matte paintings as projected depth layers matched to the previs camera, each proved by measured checks before any shot uses them. Load it after previs passes and before lighting, whenever a shot needs a new asset or a painted background.

- Source: skills/render-studio-assets-matte/SKILL.md

## Links

- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-studio-assets-matte/SKILL.md:69 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-studio-assets-matte/SKILL.md:147 names blender.render
- uses [image.cutout](../op/image.cutout.md) (`op:image.cutout`): skills/render-studio-assets-matte/lane-matte-painting.md:15 names image.cutout
- uses [image.edit](../op/image.edit.md) (`op:image.edit`): skills/render-studio-assets-matte/field-notes.md:61 names image.edit
- uses [image.geometry](../op/image.geometry.md) (`op:image.geometry`): skills/render-studio-assets-matte/field-notes.md:16 names image.geometry
- uses [image.inpaint](../op/image.inpaint.md) (`op:image.inpaint`): skills/render-studio-assets-matte/field-notes.md:16 names image.inpaint
- uses [image.lift_to_splat](../op/image.lift_to_splat.md) (`op:image.lift_to_splat`): skills/render-studio-assets-matte/lane-matte-painting.md:16 names image.lift_to_splat
- uses [image.paint](../op/image.paint.md) (`op:image.paint`): skills/render-studio-assets-matte/lane-matte-painting.md:63 names image.paint
- uses [image.perspective](../op/image.perspective.md) (`op:image.perspective`): skills/render-studio-assets-matte/SKILL.md:8 names image.perspective
- uses [image.remove_background](../op/image.remove_background.md) (`op:image.remove_background`): skills/render-studio-assets-matte/SKILL.md:77 names image.remove_background
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-studio-assets-matte/SKILL.md:77 names image.segment
- uses [image.watercolour](../op/image.watercolour.md) (`op:image.watercolour`): skills/render-studio-assets-matte/lane-matte-painting.md:63 names image.watercolour
- uses [matte.render](../op/matte.render.md) (`op:matte.render`): skills/render-studio-assets-matte/SKILL.md:13 names matte.render
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-studio-assets-matte/field-notes.md:16 names measure.visual
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-assets-matte/SKILL.md:20 names sandbox.run
- uses [video.camera_solve](../op/video.camera_solve.md) (`op:video.camera_solve`): skills/render-studio-assets-matte/field-notes.md:16 names video.camera_solve
- uses [video.depth](../op/video.depth.md) (`op:video.depth`): skills/render-studio-assets-matte/field-notes.md:16 names video.depth
- uses [video.upscale](../op/video.upscale.md) (`op:video.upscale`): skills/render-studio-assets-matte/field-notes.md:61 names video.upscale
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-studio-assets-matte/field-notes.md:33 names web.capture
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-studio-assets-matte/SKILL.md:3 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-studio-assets-matte/lane-matte-painting.md:32 names boxes
- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): skills/render-studio-assets-matte/SKILL.md:95 names Depth Anything V2 Small
- uses [geocalib](../tool/geocalib.md) (`tool:geocalib`): skills/render-studio-assets-matte/lane-matte-painting.md:31 names geocalib
- uses [gltf-transform](../tool/gltf-transform.md) (`tool:gltf-transform`): skills/render-studio-assets-matte/SKILL.md:67 names glTF Transform
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): skills/render-studio-assets-matte/SKILL.md:79 names HyperFrames
- uses [libmypaint](../tool/libmypaint.md) (`tool:libmypaint`): skills/render-studio-assets-matte/lane-matte-painting.md:39 names libmypaint
- uses [mypaint-brushes](../tool/mypaint-brushes.md) (`tool:mypaint-brushes`): skills/render-studio-assets-matte/lane-matte-painting.md:39 names mypaint-brushes
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-studio-assets-matte/SKILL.md:22 names numpy
- uses [p5.brush](../tool/p5-brush.md) (`tool:p5-brush`): skills/render-studio-assets-matte/lane-matte-painting.md:27 names p5.brush
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-studio-assets-matte/field-notes.md:41 names pin
- uses [py360convert](../tool/py360convert.md) (`tool:py360convert`): skills/render-studio-assets-matte/lane-matte-painting.md:35 names py360convert
- uses [thorvg-python](../tool/thorvg-python.md) (`tool:thorvg-python`): skills/render-studio-assets-matte/SKILL.md:80 names ThorVG
- uses [three](../tool/three.md) (`tool:three`): skills/render-studio-assets-matte/field-notes.md:33 names three.js

## Linked from

- [AnyMachine](../repo/apekshik--anymachine.md) (`repo:apekshik/anymachine`) alternative to this
- [reference-asset-compiler](../repo/raydestar--reference-asset-compiler.md) (`repo:raydestar/reference-asset-compiler`) alternative to this
