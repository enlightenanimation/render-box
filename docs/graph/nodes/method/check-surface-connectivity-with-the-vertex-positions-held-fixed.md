# Check surface connectivity with the vertex positions held fixed

Method · `method:check-surface-connectivity-with-the-vertex-positions-held-fixed`

Two generated surfaces can have identical vertices and counts while a changed diagonal produces a different section or normal.

- Source: docs/methods-geometry-mesh.md#check-surface-connectivity-with-the-vertex-positions-held-fixed
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#check-surface-connectivity-with-the-vertex-positions-held-fixed)

## Decide

Treat a vertex-placement check and a face-connectivity check as different evidence. Keep the input vertices byte-stable while testing a candidate connection. Choose a witness off the boundary and reopen the emitted triangle indices.

## Expected artifact

The boundary corners and vertex count stay fixed. The two decoded center heights are 0 and 0.5 units. Check a held-out interior point or normal before selecting a topology for the intended surface.

## Check

Save four control points around a square with one corner one unit higher. Triangulate along each of its diagonals on the same four positions. Compare the center height and projected section.

## Failure clue

Save four control points around a square with one corner one unit higher.

## Provenance

[Pinned source](https://github.com/LoHhhha/LATO.2/blob/650b48fb1257c83ec1358f0c9f1d95d5cb9c7468/readme.md#L160) · [Terms](https://github.com/LoHhhha/LATO.2/blob/650b48fb1257c83ec1358f0c9f1d95d5cb9c7468/LICENSE) (MIT source).
