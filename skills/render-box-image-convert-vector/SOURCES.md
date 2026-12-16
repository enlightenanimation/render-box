# Sources: render-box-image-convert-vector

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- This engine's own op table (`ops.py`) and command builders (`worker/ops_tools.py`, `worker/tool_run.py`): parameter names and ranges, the refusals, the output file names, the vips, resvg, librsvg and vtracer calls behind each op.
- `docs/ml-models.md`, "Image and vector": the tools behind the three ops.
- libvips, https://www.libvips.org/API/current/, LGPL-2.1-or-later (docs licence unstated, facts only): `vips copy`, `vipsthumbnail` sizing and smart crop, `gaussblur`.
- resvg, https://github.com/linebender/resvg, MPL-2.0: SVG rasterising with width, height and zoom.
- librsvg, https://gitlab.gnome.org/GNOME/librsvg, LGPL-2.1-or-later: SVG to PDF.
- vtracer, https://github.com/visioncortex/vtracer, MIT: colour or binary tracing, spline, polygon or pixel paths, speckle filter and colour precision.
- picosvg, https://github.com/googlefonts/picosvg, Apache-2.0: svg.simplify's rewrite of an SVG to plain filled paths (strokes outlined, clips and transforms applied).
