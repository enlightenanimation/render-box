# Choose shell and solid voxel occupancy for different readouts

Method · `method:choose-shell-and-solid-voxel-occupancy-for-different-readouts`

A shell grid describes where the boundary lies. A filled grid also assigns the enclosed interior.

- Source: docs/methods-geometry-mesh.md#choose-shell-and-solid-voxel-occupancy-for-different-readouts
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#choose-shell-and-solid-voxel-occupancy-for-different-readouts)

## Decide

Define the meaning of an occupied voxel before converting the mesh. Preserve intended cavities as separate voids if the fill method would erase them.

## Expected artifact

Probe a boundary cell, material cell, cavity cell and exterior cell. The material-filled result keeps the intended cavity empty. Report the convention and cell volume with any occupancy-derived estimate.

## Check

Voxelize a closed hollow teaching cube with a known interior sample and an exterior sample. Compare the original shell, a version with its intended material filled, and a blanket hole fill.

## Provenance

[mikedh/trimesh at pinned source](https://github.com/mikedh/trimesh/blob/28802bd988de46663ed599de475f72f3315f5d7c/trimesh/voxel/morphology.py) · [Terms](https://github.com/mikedh/trimesh/blob/28802bd988de46663ed599de475f72f3315f5d7c/LICENSE.md) (MIT).

## Links

- uses [trimesh](../tool/trimesh.md) (`tool:trimesh`): docs/methods-geometry-mesh.md#choose-shell-and-solid-voxel-occupancy-for-different-readouts names trimesh
