# puppet.from_layers

Render Box operation · `op:puppet.from_layers`

Turns a layered drawing into the rig puppet.render draws.

- Source: ops.py (OPS['puppet.from_layers'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: puppet.from_layers, 分层图转木偶

## Guidance

Turns a layered drawing into the rig puppet.render draws. drawing is an OpenRaster file (.ora, which Krita, GIMP and MyPaint export) of up to 64 visible layers. Each visible layer becomes a part trimmed to its opaque pixels; the layer's name is the part's id, and id@parent makes it a child of that part. A layer named id.pivot is not drawn: the middle of what is painted on it is where id turns. Without one a part turns about the middle of where its box overlaps its parent's, or its own middle. Parts draw in the drawing's order. Writes out/rig.json (render.puppet_rig.v1 at the drawing's size, a white background to change in the file, fps 24 unless fps says otherwise), out/parts/<id>.png and out/layers.json: each part's box and where its pivot came from, and rest_matches_drawing, the parts put back from the rig compared with the drawing pixel for pixel (the call fails when they differ). Pass the rig and the parts to puppet.render under the names the rig uses (parts/<id>.png). Layer opacity is baked in; other blend modes are named, not kept. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for layered drawings into a puppet rig. Not for drawing the puppet: use puppet.render.

## Choice

- Best for: layered drawings into a puppet rig
- Not for: drawing the puppet
- Instead: `puppet.render`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: ora, which Krita, GIMP and MyPaint export) of up to 64 visible layers; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['puppet.from_layers'] guidance
- Evidence (costs, estimate): design estimate, not a live call: Pillow reads, trims and writes each layer
- Evidence (limits, row): ops.py OPS['puppet.from_layers'] params and guidance
- Evidence (instead, row): ops.py OPS['puppet.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenRaster file format](https://www.openraster.org/) · Reviewed 2026-12-13 · puppet.from_layers reads stack.xml and each layer's PNG from the .ora archive.
  **Limit** · Only normal blending is kept; group stacks are read flat and parents come from layer names.
