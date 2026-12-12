# render-studio-assets-matte

Render Box skill · `skill:render-studio-assets-matte`

Build the film's 3D assets (props, machines, characters, rigs, face shapes) as named-part Blender scenes exported to GLB, and its matte paintings as projected depth layers matched to the previs camera, each proved by measured checks before any shot uses them. Load it after previs passes and before lighting, whenever a shot needs a new asset or a painted background.

- Source: skills/render-studio-assets-matte/SKILL.md

## Links

- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-studio-assets-matte/SKILL.md:69 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-studio-assets-matte/SKILL.md:149 names blender.render
- uses [image.remove_background](../op/image.remove_background.md) (`op:image.remove_background`): skills/render-studio-assets-matte/SKILL.md:77 names image.remove_background
- uses [image.segment](../op/image.segment.md) (`op:image.segment`): skills/render-studio-assets-matte/SKILL.md:77 names image.segment
- uses [matte.render](../op/matte.render.md) (`op:matte.render`): skills/render-studio-assets-matte/SKILL.md:13 names matte.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-assets-matte/SKILL.md:20 names sandbox.run
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-studio-assets-matte/SKILL.md:3 names Blender
- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): skills/render-studio-assets-matte/SKILL.md:95 names Depth Anything V2 Small
- uses [gltf-transform](../tool/gltf-transform.md) (`tool:gltf-transform`): skills/render-studio-assets-matte/SKILL.md:67 names glTF Transform
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): skills/render-studio-assets-matte/SKILL.md:79 names HyperFrames
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-studio-assets-matte/SKILL.md:22 names numpy
- uses [thorvg-python](../tool/thorvg-python.md) (`tool:thorvg-python`): skills/render-studio-assets-matte/SKILL.md:80 names ThorVG

## Linked from

- [AnyMachine](../repo/apekshik--anymachine.md) (`repo:apekshik/anymachine`) alternative to this
- [reference-asset-compiler](../repo/raydestar--reference-asset-compiler.md) (`repo:raydestar/reference-asset-compiler`) alternative to this
