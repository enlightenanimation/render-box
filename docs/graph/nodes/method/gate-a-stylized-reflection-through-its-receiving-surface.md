# Gate a stylized reflection through its receiving surface

Method · `method:gate-a-stylized-reflection-through-its-receiving-surface`

A dramatic polished floor can use an intentionally simple reflected scene. Without receiver coverage, mirrored props can extend across its edge or onto the wall.

- Source: docs/methods-lighting-shading.md#gate-a-stylized-reflection-through-its-receiving-surface
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#gate-a-stylized-reflection-through-its-receiving-surface)

## Decide

Render a receiver mask or stencil before the reflected pass. Draw the scene with that gate and handle the receiving surface blend separately.

## Expected artifact

The reflection appears over the intended receiver and leaves exterior tiles untouched. An ungated pass paints at least one exterior sample.

## Check

Place a bright reflected prop so its projection crosses a black and white tiled floor edge. Sample both sides at matched depth.

## Provenance

[Pinned upstream reference](https://github.com/bkaradzic/bgfx/blob/9e22a8cde43bbb35a185491aac090dcee6c216ab/examples/13-stencil/stencil.cpp#L414) · [Upstream terms](https://github.com/bkaradzic/bgfx/blob/9e22a8cde43bbb35a185491aac090dcee6c216ab/LICENSE#L3) (BSD-2-Clause).
