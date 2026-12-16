# Bind per-face labels to the connectivity after mesh conversion

Method · `method:bind-per-face-labels-to-the-connectivity-after-mesh-conversion`

Repacking mesh connectivity can reorder faces with the same surface outline, label totals and area by category. The face labels can still end up on different triangles.

- Source: docs/methods-geometry-mesh.md#bind-per-face-labels-to-the-connectivity-after-mesh-conversion
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#bind-per-face-labels-to-the-connectivity-after-mesh-conversion)

## Decide

Carry a source face ID or an explicit mapping with the face-domain values. Bind an ordinal label table to the exact ordered connectivity it labels. Keep the same vertex identity and coordinate frame when comparing separately exported faces.

## Expected artifact

Verify which original triangle has each category. Pair every face ID with its coordinates in the saved frame. Inspect the colored regions under the same camera. A changed order calls for a mapping when the face identities remain stable. A changed geometry or split face needs new correspondence evidence.

## Check

Give two equal-area regions different categories. Permute the face rows once and reopen a table that still follows the old order. Compare its label totals and assigned area with label readback by stable face ID. Then apply the intended mapping and repeat both measurements on the same mesh. Measure: Compare labels per stable face identity and normalized vertex positions on the reopened mesh. Record label totals and total category areas as independent aggregate checks. Control: Hold geometry, label totals, area and camera. Reorder the mesh face rows while holding the earlier table. Compare that result with the same rows after an identity-based remap. Inputs: Bind the source face IDs, both connectivity orders, category table and its source order, vertex positions and coordinate frame, and the compared region readback. | Outcome | Pattern | Next step | | --- | --- | --- | | `labels-follow-face` | All categories remain bound to the same face identities and positions. Held totals and areas also agree. | Confirm the visible identities after a look change. | | `labels-follow-earlier-order` | The label histogram and category areas agree, but a label still occupies the earlier ordinal and has moved to another face. | Join the rows by stable identity, then reread both the face labels and the picture. |

## Failure clue

Give two equal-area regions different categories.

## Provenance

[Kitware/VTK pinned source](https://github.com/Kitware/VTK/blob/ded0276f9af0cc5efa8d019e014ea2b6379e9399/Common/DataModel/vtkCellArray.h) · [Rights](https://github.com/Kitware/VTK/blob/ded0276f9af0cc5efa8d019e014ea2b6379e9399/Copyright.txt) (BSD-3-Clause)

## Links

- uses [vtk](../tool/vtk.md) (`tool:vtk`): docs/methods-geometry-mesh.md#bind-per-face-labels-to-the-connectivity-after-mesh-conversion names vtk
