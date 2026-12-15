# image.ink_flow

Render Box operation · `op:image.ink_flow`

Ink dropped in still water, simulated in numpy on CPU (Stam's stable fluids: the water carries the ink, the ink pulls the water down, and a pressure solve keeps the water from gaining or losing).

- Source: ops.py (OPS['image.ink_flow'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.ink_flow, 水墨晕染效果

## Guidance

Ink dropped in still water, simulated in numpy on CPU (Stam's stable fluids: the water carries the ink, the ink pulls the water down, and a pressure solve keeps the water from gaining or losing). width and height (32 to 1024, default 256) size the grid and the frames; frames (default 48) how many; drops (1 to 12, default 3) how many drops start near the top, seeded. colours lists the paper then 1 to 4 inks (#rrggbb; default deep blue on warm paper), the drops taking the inks in turn. sink (default 1) is how fast ink falls; swirl (default 1) how much it curls. The grid wraps at its edges, so frame the shot inside them. For a painted look run image.watercolour on the frames; enlarge with video.upscale for 1080p. Writes out/frames/0001.png and on, and out/ink.json (ink mass each frame and the largest divergence). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for simulated ink in still water. Not for painting a picture: use image.paint.

## Choice

- Best for: simulated ink in still water
- Not for: painting a picture
- Instead: `image.paint`
- Costs: cpu on cpu, start 45.0 s, 6 s per image (estimate)
- Limits: drops (1 to 12, default 3) how many drops start near the top, seeded; colours lists the paper then 1 to 4 inks (#rrggbb; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['image.ink_flow'] guidance
- Evidence (costs, estimate): design estimate, not a live call: two solver steps a frame on a 256 px grid
- Evidence (limits, row): ops.py OPS['image.ink_flow'] params and guidance
- Evidence (instead, row): ops.py OPS['image.paint'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.ink_flow: its guidance names numpy

## Linked from

- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Stam, Stable Fluids (SIGGRAPH 1999)](https://www.dgp.toronto.edu/public_user/stam/reality/Research/pdf/ns.pdf) · Reviewed 2026-12-14 · image.ink_flow follows the paper's steps: advect by tracing back along the velocity, add forces, and project the velocity to zero divergence with a pressure solve; the code is Render Box's own numpy.
  **Limit** · A coarse wrapping grid with semi-Lagrangian advection loses fine detail and some ink mass over long runs; it is a look, not a measurement.
