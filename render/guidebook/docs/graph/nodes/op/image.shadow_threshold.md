# image.shadow_threshold

Render Box operation · `op:image.shadow_threshold`

Builds the face shadow map an anime face shader reads, from shadow masks painted by hand, in numpy and SciPy on CPU.

- Source: ops.py (OPS['image.shadow_threshold'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.shadow_threshold, 阴影阈值分层

## Guidance

Builds the face shadow map an anime face shader reads, from shadow masks painted by hand, in numpy and SciPy on CPU. masks names 2 to 16 pictures of one size, one for each light angle, in order from the light where the least of the face is lit (the light behind or beside) to where the most is (the light in front): white is lit, black is shade (threshold, default 128, splits them). Each mask's lit area must hold every earlier one's; a few stray pixels are joined, more is refused. Between two masks each pixel gets a value by how far it lies from the two shadow edges (exact Euclidean distance), so the edge slides smoothly between the shapes drawn. out/shadow_map.png is grey (bits 16 by default, or 8): a pixel is lit when the light's step s, 0 at the first mask and 1 at the last, is at least its value over the top less one; pure white is never lit. In the shader take s from the angle between the head's forward and the light in the head's horizontal plane, mirror the map's U when the light is on the other side, and step the toon colour on value <= s (render-box-blender looks.md has the Cycles toon route). Paint the masks on the face's UV layout. Writes out/shadow_map.png and out/shadow_map.json (each mask's lit share and how to read the map). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for anime face shadow maps from painted masks. Not for general shading: use image.paint.

## Choice

- Best for: anime face shadow maps from painted masks
- Not for: general shading
- Instead: `image.paint`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: masks names 2 to 16 pictures of one size, one for each light angle, in order from the light where the least of the face is lit (the light be; a few stray pixels are joined, more is refused; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.shadow_threshold'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one exact distance transform a mask at 1024 px
- Evidence (limits, row): ops.py OPS['image.shadow_threshold'] params and guidance
- Evidence (instead, row): ops.py OPS['image.paint'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.shadow_threshold: writes out/shadow_map.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.shadow_threshold: writes out/shadow_map.png
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.shadow_threshold: its guidance names numpy
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row image.shadow_threshold: its guidance names scipy

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SciPy ndimage.distance_transform_edt](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.distance_transform_edt.html) · Reviewed 2026-12-14 · image.shadow_threshold places each pixel between two painted shadow edges by its exact Euclidean distance to each, from SciPy's transform; the masks-to-one-map method, used for anime face shadows, and the code that blends them are Render Box's own.
  **Limit** · The map is only as good as the masks: they must nest, the light swinging one way, and the shader must take the light's angle in the head's own plane.
