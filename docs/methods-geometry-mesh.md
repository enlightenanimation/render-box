# Verified Methods: Geometry, Meshes & Curves

Ten meaning-checked, permissively licensed methods for mesh topology, curves, voxels, clipping, and surface metrics.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Align grid metrics before a voxel boolean

Two index-aligned sparse fields can be shifted or differently scaled in world space and describe different boolean operands.

### Choose

Pick the output grid and map both inputs into its world coordinate convention before forming a level-set union or difference. Rebuild valid distances if the subsequent stage needs them.

### Test

Use two identical sphere arrays with different world origins. Compare a union using shared raw indices with one using a common world grid.

### Verify

Read both world centers and the union extent along their separation axis. The invalid union collapses two operands into one while the aligned union spans both centers.

[Pinned academysoftwarefoundation/openvdb source](https://github.com/academysoftwarefoundation/openvdb/blob/f28614d90ce02736865e5db1da10b931f78e67a3/openvdb/openvdb/tools/Composite.h) · [Terms](https://github.com/academysoftwarefoundation/openvdb/blob/f28614d90ce02736865e5db1da10b931f78e67a3/LICENSE) (Apache-2.0).

## Audit enclosed volume after area-preserving mesh smoothing

A smoothed shell can retain its topology and silhouette while it contracts. A science or fabrication illustration can silently change scale.

### Choose

For a closed oriented mesh, record enclosed volume and a feature scale before smoothing. If volume is a required invariant, choose an algorithm or an explicit volume correction and verify local shape separately.

### Test

Smooth a closed toy shell with a fixed set of local perturbations. Compare area rescaling with a volume-preserving variant over the same number of iterations.

### Verify

The intended variant stays within the authored volume tolerance. The area-rescaled control passes an area comparison but need not pass volume. Check local extents alongside both totals.

[Pinned upstream reference](https://github.com/pmp-library/pmp-library/blob/6221d8f531a9b32893a4f4079c96702471334503/src/pmp/algorithms/smoothing.cpp#L100) · [Upstream terms](https://github.com/pmp-library/pmp-library/blob/6221d8f531a9b32893a4f4079c96702471334503/LICENSE.txt) (MIT).

## Bind per-face labels to the connectivity after mesh conversion

Repacking mesh connectivity can reorder faces with the same surface outline, label totals and area by category. The face labels can still end up on different triangles.

### Choose

Carry a source face ID or an explicit mapping with the face-domain values. Bind an ordinal label table to the exact ordered connectivity it labels. Keep the same vertex identity and coordinate frame when comparing separately exported faces.

### Test

Give two equal-area regions different categories. Permute the face rows once and reopen a table that still follows the old order. Compare its label totals and assigned area with label readback by stable face ID. Then apply the intended mapping and repeat both measurements on the same mesh.

### Verify

Verify which original triangle has each category. Pair every face ID with its coordinates in the saved frame. Inspect the colored regions under the same camera. A changed order calls for a mapping when the face identities remain stable. A changed geometry or split face needs new correspondence evidence.

[Kitware/VTK pinned source](https://github.com/Kitware/VTK/blob/ded0276f9af0cc5efa8d019e014ea2b6379e9399/Common/DataModel/vtkCellArray.h) · [Rights](https://github.com/Kitware/VTK/blob/ded0276f9af0cc5efa8d019e014ea2b6379e9399/Copyright.txt) (BSD-3-Clause)

### Distinguishing check

Measure: Compare labels per stable face identity and normalized vertex positions on the reopened mesh. Record label totals and total category areas as independent aggregate checks.
Control: Hold geometry, label totals, area and camera. Reorder the mesh face rows while holding the earlier table. Compare that result with the same rows after an identity-based remap.
Inputs: Bind the source face IDs, both connectivity orders, category table and its source order, vertex positions and coordinate frame, and the compared region readback.
Coverage: labels-follow-face = face label ordinal mesh category connectivity triangle area | correct mapped current matched stable part unchanged
Coverage: labels-follow-earlier-order = face label ordinal mesh category connectivity triangle area | wrong swapped earlier held stale array

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `labels-follow-face` | All categories remain bound to the same face identities and positions. Held totals and areas also agree. | [Confirm the visible identities after a look change](./verify-visible-part-ids-across-look-variants.md). |
| `labels-follow-earlier-order` | The label histogram and category areas agree, but a label still occupies the earlier ordinal and has moved to another face. | [Join the rows by stable identity](./join-reconstruction-records-by-stable-ids-with-sparse-storage-indices.md), then reread both the face labels and the picture. |

## Bound fitted curve error around a drawn cusp

A low overall outline error can still round off one deliberate sharp decision in a drawing.

### Choose

Locate specified cusps before fitting and treat each side as its own span. Compare maximum deviation near the corner as well as aggregate fit.

### Test

Fit a rounded arc with one angular join using one global tolerance and using a split at the join.

### Verify

Both candidates may pass a global distance average. The chosen one retains the intended two one-sided tangents and bounds the local deviation.

[Pinned upstream reference](https://github.com/linebender/kurbo/blob/f978aa9e1e5c47804fb7bce0b3fa9ec665cca8fc/kurbo/src/fit.rs#L97) · [Upstream terms](https://github.com/linebender/kurbo/blob/f978aa9e1e5c47804fb7bce0b3fa9ec665cca8fc/LICENSE-MIT) · [Alternative upstream terms](https://github.com/linebender/kurbo/blob/f978aa9e1e5c47804fb7bce0b3fa9ec665cca8fc/LICENSE-APACHE) (Apache-2.0 OR MIT).

## Check surface connectivity with the vertex positions held fixed

Two generated surfaces can have identical vertices and counts while a changed diagonal produces a different section or normal.

### Choose

Treat a vertex-placement check and a face-connectivity check as different evidence. Keep the input vertices byte-stable while testing a candidate connection. Choose a witness off the boundary and reopen the emitted triangle indices.

### Test

Save four control points around a square with one corner one unit higher. Triangulate along each of its diagonals on the same four positions. Compare the center height and projected section.

### Verify

The boundary corners and vertex count stay fixed. The two decoded center heights are 0 and 0.5 units. Check a held-out interior point or normal before selecting a topology for the intended surface.

[Pinned source](https://github.com/LoHhhha/LATO.2/blob/650b48fb1257c83ec1358f0c9f1d95d5cb9c7468/readme.md#L160) · [Terms](https://github.com/LoHhhha/LATO.2/blob/650b48fb1257c83ec1358f0c9f1d95d5cb9c7468/LICENSE) (MIT source).

## Check whether polygon mesh conversion drops interior rings

Some polygon-to-mesh conversion paths only carry exterior rings.

### Choose

Check the conversion's treatment of holes before accepting region weights. Use explicit subtraction or a supported hole-aware route when the interior is excluded.

### Test

Use a square surrounding an inner square with a much higher field value. Compare an exterior-only average to an audited region average.

### Verify

The exported excluded region has zero interior weight. The exterior-only rival is pulled toward the high inner values.

[Pinned upstream reference](https://github.com/pangeo-data/xESMF/blob/94bd7abb02dc1984b9bcae8f13ae19e5258d9fd0/xesmf/frontend.py#L663) · [Upstream terms](https://github.com/pangeo-data/xESMF/blob/94bd7abb02dc1984b9bcae8f13ae19e5258d9fd0/LICENSE) (MIT).

## Choose shell and solid voxel occupancy for different readouts

A shell grid describes where the boundary lies. A filled grid also assigns the enclosed interior.

### Choose

Define the meaning of an occupied voxel before converting the mesh. Preserve intended cavities as separate voids if the fill method would erase them.

### Test

Voxelize a closed hollow teaching cube with a known interior sample and an exterior sample. Compare the original shell, a version with its intended material filled, and a blanket hole fill.

### Verify

Probe a boundary cell, material cell, cavity cell and exterior cell. The material-filled result keeps the intended cavity empty. Report the convention and cell volume with any occupancy-derived estimate.

[mikedh/trimesh at pinned source](https://github.com/mikedh/trimesh/blob/28802bd988de46663ed599de475f72f3315f5d7c/trimesh/voxel/morphology.py) · [Terms](https://github.com/mikedh/trimesh/blob/28802bd988de46663ed599de475f72f3315f5d7c/LICENSE.md) (MIT).

## Choose signed and unsigned distance from an authored curve separately

Distance magnitudes alone do not tell a viewer which side of an oriented curve a region lies on.

### Choose

Save the curve direction and declare where the sign is required. Draw unsigned distance when the two sides have the same meaning or the orientation is undefined.

### Test

Draw bands next to a directed straight segment on a triangulated plane. Swap its endpoints and compare samples equally spaced on opposite sides, away from the ends.

### Verify

Both unsigned magnitudes stay the same. The sign assignment flips when the curve orientation reverses. The figure should keep zero on the curve and name the sign convention.

[nmwsharp/geometry-central at pinned source](https://github.com/nmwsharp/geometry-central/blob/d30963c14a74365a5de5501fcf1d231e9152e235/src/surface/signed_heat_method.cpp) · [Terms](https://github.com/nmwsharp/geometry-central/blob/d30963c14a74365a5de5501fcf1d231e9152e235/LICENSE) (MIT).

## Clip a triangle that crosses the near plane

Keep the visible part of a triangle that straddles the camera’s near plane.

### Choose

Clip partially visible polygons in homogeneous coordinates before perspective division. Keep visibility clipping separate from rejecting a fully hidden primitive. Preserve source vertices and their visible intersections as an editable diagnostic.

### Test

Use a triangle with uniform W = 1, two vertices at clip Z = 0 and one at Z = −2 under a negative-one-to-one depth convention. Clip against Z = −W. The two new intersections should lie halfway along the edges that cross the near plane. Compare with a control that rejects the whole triangle.

### Verify

Save the input triangle, clipped polygon and wireframe preview. Verify the two intersections and the surviving visible area. A hand-computed clip-space fixture works without a renderer. Confirm rasterization in the actual host before relying on it.

[FauxGL homogeneous clip planes and implementation](https://github.com/fogleman/fauxgl/blob/abf826acbbbdd68114b32f9a6b7e6db1bd79d45a/clipping.go) · [MIT notice](https://github.com/fogleman/fauxgl/blob/abf826acbbbdd68114b32f9a6b7e6db1bd79d45a/LICENSE.md)

## Compare the sampled triangle area with the painted patch proportion

A densely triangulated region can get too many random samples when every triangle receives the same chance.

### Choose

Use physical surface area as the baseline selection weight. Document any authored density separately.

### Test

Triangulate one half of a rectangle with two triangles and the equal-area half with 24. Count samples on each half over a fixed run.

### Verify

The count approaches an even split within sampling error. Equal-triangle selection piles up markers in the dense half.

[Pinned upstream reference](https://github.com/BrunoLevy/geogram/blob/308296914aebc4f023b7e6b063dec71560263ca2/src/lib/geogram/mesh/mesh_sampling.h#L59) · [Upstream terms](https://github.com/BrunoLevy/geogram/blob/308296914aebc4f023b7e6b063dec71560263ca2/LICENSE) (BSD-3-Clause).
