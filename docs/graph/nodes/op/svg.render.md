# svg.render

Render Box operation · `op:svg.render`

Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg.

- Source: ops.py (OPS['svg.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: SVG to PNG, rasterize vector, svg.render, 矢量图栅格化

## Guidance

Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [librsvg](../tool/librsvg.md) (`tool:librsvg`): ops.py row svg.render: its guidance names librsvg
- uses [resvg](../tool/resvg.md) (`tool:resvg`): ops.py row svg.render: its guidance names resvg

## Linked from

- [SVG](../format/svg.md) (`format:svg`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [resvg static SVG rasterization](https://github.com/linebender/resvg) · Reviewed 2026-12-12 · svg.render uses resvg for default PNG output. The wrapper points resources at the working directory and accepts width or height sizing, or zoom alone.
  **Limit** · Zoom cannot be combined with explicit dimensions. PDF uses a different renderer, so compare fonts and filters separately.
- [librsvg rsvg-convert PDF backend](https://github.com/GNOME/librsvg/blob/main/rsvg_convert/src/main.rs) · Reviewed 2026-12-12 · svg.render with format pdf invokes rsvg-convert -f pdf on the supplied SVG. The worker forwards the chosen size or zoom.
  **Limit** · The PDF path has no animation controls or selectable export backend. A PDF can contain rasterized content.
