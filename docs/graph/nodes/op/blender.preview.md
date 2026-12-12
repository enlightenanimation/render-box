# blender.preview

Render Box operation · `op:blender.preview`

Blender Cycles (on a GPU where the machine has one: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN.png a frame: a scene from a .blend input, from a Python script run on...

- Source: ops.py (OPS['blender.preview'])
- Status: offered
- State: world_derived
- Operation version 2
- Eligible workers in preference order · g4, l4, cpu
- Also called: blender, playblast, viewport preview, 视口预览
- 'blender' also names, in rank order: `tool:blender`, `repo:blender/blender`

## Guidance

Blender Cycles (on a GPU where the machine has one: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN.png a frame: a scene from a .blend input, from a Python script run on Blender's factory startup scene (its cube, camera and light; clear them first for an empty one), or a script applied to the .blend. Send the whole range as one call: a range longer than 24 frames splits into items of 24 frames, each rendered on its own machine at once. EEVEE and Workbench are not offered. When the look is right, send the same inputs to blender.render for the final frames. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.preview: its guidance names Blender

## Linked from

- [Match a reference image in Blender by written analysis and screenshot convergence](../method/match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence.md) (`method:match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [Blender asset QA ship verdict with required screenshot angles](../verifier/blender-asset-qa-ship-verdict-with-required-angles.md) (`verifier:blender-asset-qa-ship-verdict-with-required-angles`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Cycles render sample properties](https://raw.githubusercontent.com/blender/blender/main/intern/cycles/blender/addon/properties.py) · Reviewed 2026-12-12 · blender.preview uses Cycles render samples over an inclusive frame_start to frame_end interval. Supply a blend or script and a samples value from 1 to 16.
  **Limit** · The preview is a rendered frame. The viewport preview sample setting is separate. Sampling noise can conceal thin geometry.
