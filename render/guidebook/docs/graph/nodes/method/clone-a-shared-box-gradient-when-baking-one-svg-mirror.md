# Clone a shared box gradient when baking one SVG mirror

Method · `method:clone-a-shared-box-gradient-when-baking-one-svg-mirror`

Baking one reflection into editable shape coordinates can turn the paint direction into a separate decision. Other shapes can still refer to the same definition.

- Source: docs/methods-typography-layout.md#clone-a-shared-box-gradient-when-baking-one-svg-mirror
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-typography-layout.md#clone-a-shared-box-gradient-when-baking-one-svg-mirror)

## Decide

For an axis-aligned mirror of a shape with an untransformed object-bounding-box gradient, clone the gradient under a new identifier. Reflect its normalized endpoint or center coordinates on the mirrored axes and rebind only the edited shape. Check the coordinate system before applying this procedure to another gradient.

## Expected artifact

Reopen both SVG references and their decoded pixels. The selected mark agrees with the retained-transform reference and the unedited mark keeps its original paint. Reversing the shared resource changes the unedited mark.

## Check

Render two marks with the same left-to-right gradient. Keep one reflected by a retained transform as the reference. Bake the selected mark's reflection into its geometry and compare a private mirrored definition with an in-place edit of the shared definition.

## Provenance

[SVG-Edit coordinate remapping](https://github.com/SVG-Edit/svgedit/blob/c44f061d2f9a626d2771cc931298af5a45522d87/packages/svgcanvas/core/coords.js#L95-L143) · [MIT terms](https://github.com/SVG-Edit/svgedit/blob/c44f061d2f9a626d2771cc931298af5a45522d87/LICENSE-MIT.txt)
