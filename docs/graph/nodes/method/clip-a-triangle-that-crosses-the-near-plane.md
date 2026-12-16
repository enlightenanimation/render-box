# Clip a triangle that crosses the near plane

Method · `method:clip-a-triangle-that-crosses-the-near-plane`

Keep the visible part of a triangle that straddles the camera’s near plane.

- Source: docs/methods-geometry-mesh.md#clip-a-triangle-that-crosses-the-near-plane
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#clip-a-triangle-that-crosses-the-near-plane)

## Decide

Clip partially visible polygons in homogeneous coordinates before perspective division. Keep visibility clipping separate from rejecting a fully hidden primitive. Preserve source vertices and their visible intersections as an editable diagnostic.

## Expected artifact

Save the input triangle, clipped polygon and wireframe preview. Verify the two intersections and the surviving visible area. A hand-computed clip-space fixture works without a renderer. Confirm rasterization in the actual host before relying on it.

## Check

Use a triangle with uniform W = 1, two vertices at clip Z = 0 and one at Z = −2 under a negative-one-to-one depth convention. Clip against Z = −W. The two new intersections should lie halfway along the edges that cross the near plane. Compare with a control that rejects the whole triangle.

## Failure clue

Use a triangle with uniform W = 1, two vertices at clip Z = 0 and one at Z = −2 under a negative-one-to-one depth convention. Clip against Z = −W. Compare with a control that rejects the whole triangle. Save the input triangle, clipped polygon and wireframe preview. A hand-computed clip-space fixture works without a renderer.

## Provenance

[FauxGL homogeneous clip planes and implementation](https://github.com/fogleman/fauxgl/blob/abf826acbbbdd68114b32f9a6b7e6db1bd79d45a/clipping.go) · [MIT notice](https://github.com/fogleman/fauxgl/blob/abf826acbbbdd68114b32f9a6b7e6db1bd79d45a/LICENSE.md)
