# svg.simplify

Render Box operation · `op:svg.simplify`

Rewrites a messy SVG as plain filled paths with picosvg (Google Fonts, Apache-2.0): strokes become outlines, clip paths, transforms, use and nested svg are applied, groups and shapes that paint nothing go, and only path elements with...

- Source: ops.py (OPS['svg.simplify'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: flatten svg, outline strokes, svg.simplify, 矢量简化

## Guidance

Rewrites a messy SVG as plain filled paths with picosvg (Google Fonts, Apache-2.0): strokes become outlines, clip paths, transforms, use and nested svg are applied, groups and shapes that paint nothing go, and only path elements with fills remain (gradients stay in defs). Writes out/simple.svg and out/simple.json (the elements before and after, the path count, the bytes, and the check). The check draws the source and the result with resvg at 512 px and refuses the result when more than 1 % of the pixels change by more than 64 levels. ndigits (default 3) rounds the coordinates. Text, masks, filters, patterns and images are refused by name; drop_unsupported true leaves them out (and the check then reports only). Best for logos, icons and drawings before a Lottie shape layer, a path tween (svg.morph), a pen plot or a colour font. Not for turning a raster into vectors: use svg.trace; not for a picture: use svg.render. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for messy SVG turned into plain filled paths. Not for tracing a raster picture: use svg.trace.

## Choice

- Best for: messy SVG turned into plain filled paths
- Not for: tracing a raster picture
- Instead: `svg.trace`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per image (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['svg.simplify'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['svg.simplify'] params and guidance
- Evidence (instead, row): ops.py OPS['svg.trace'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row svg.simplify: writes out/simple.json
- uses [SVG](../format/svg.md) (`format:svg`): ops.py row svg.simplify: writes out/simple.svg
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): ops.py row svg.simplify: its guidance names Lottie
- uses [picosvg](../tool/picosvg.md) (`tool:picosvg`): ops.py row svg.simplify: its guidance names picosvg
- uses [resvg](../tool/resvg.md) (`tool:resvg`): ops.py row svg.simplify: its guidance names resvg

## Linked from

- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [picosvg](../tool/picosvg.md) (`tool:picosvg`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [picosvg README](https://github.com/googlefonts/picosvg) · Reviewed 2026-12-14 · svg.simplify: rewrites SVG to defs, groups and absolute paths, strokes and clips through Skia; no filter or mask; Apache-2.0
  **Limit** · A style element is not supported: exports from tools such as Illustrator often carry one, and when it sat inside defs it was ignored silently and fills turned black.
- [Support the style element or error out](https://github.com/googlefonts/picosvg/issues/296) · Reviewed 2026-12-14 · svg.simplify: a style inside defs was silently ignored giving black paths; style is not supported
  **Limit** · A style element is not supported: exports from tools such as Illustrator often carry one, and when it sat inside defs it was ignored silently and fills turned black.
- [Error when removing comment in large SVG with image](https://github.com/googlefonts/picosvg/issues/297) · Reviewed 2026-12-14 · svg.simplify: image and style elements raise bad element errors
  **Limit** · A style element is not supported: exports from tools such as Illustrator often carry one, and when it sat inside defs it was ignored silently and fills turned black.
