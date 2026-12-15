# render-box-materials

Render Box skill · `skill:render-box-materials`

Make tileable physically based materials on Render Box with material.synth - a small graph of real material names (Brick, Concrete, Rust, Stainless Steel, 122 measured in Physically Based's CC0 table) and a pattern, drawn into albedo, normal, roughness, metallic and height maps that are checked to tile and to stay within measured values, with a Blender helper that puts them on objects. Load it before you texture a Blender scene, pick a material's colour or roughness by hand, or make a texture that must repeat.

- Source: skills/render-box-materials/SKILL.md

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-materials/SKILL.md:47 names blender.render
- uses [material.synth](../op/material.synth.md) (`op:material.synth`): skills/render-box-materials/SKILL.md:3 names material.synth
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-materials/SKILL.md:66 names sandbox.run
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-materials/SKILL.md:3 names Blender
- uses [colour-science](../tool/colour-science.md) (`tool:colour-science`): skills/render-box-materials/SKILL.md:62 names colour-science
- uses [openexr](../tool/openexr.md) (`tool:openexr`): skills/render-box-materials/SKILL.md:62 names openexr
- uses [openimageio](../tool/openimageio.md) (`tool:openimageio`): skills/render-box-materials/SKILL.md:62 names OpenImageIO

## Linked from

- [Architectural visualisation pipeline](../pipeline/archviz.md) (`pipeline:archviz`) uses this
- [Product visualisation pipeline](../pipeline/product-viz.md) (`pipeline:product-viz`) uses this
