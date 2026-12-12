# svg.trace

Render Box operation · `op:svg.trace`

Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths.

- Source: ops.py (OPS['svg.trace'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: raster to vector, svg.trace, vectorize bitmap, 位图矢量化

## Guidance

Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [vtracer](../tool/vtracer.md) (`tool:vtracer`): ops.py row svg.trace: its guidance names vtracer

## Linked from

- [ERNIE Unlimited SVG](../model/ernie-unlimited-svg.md) (`model:ernie-unlimited-svg`) alternative to this
- [VCode](../repo/csu-jpg--vcode.md) (`repo:csu-jpg/vcode`) alternative to this
- [OmniSVG](../repo/omnisvg--omnisvg.md) (`repo:omnisvg/omnisvg`) alternative to this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
