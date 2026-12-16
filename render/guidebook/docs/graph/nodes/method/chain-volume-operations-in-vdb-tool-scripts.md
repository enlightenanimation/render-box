# Chain volume operations in vdb_tool command scripts

Method · `method:chain-volume-operations-in-vdb-tool-scripts`

Run mesh-to-level-set, dilate, erode, filter and level-set-to-mesh steps as one vdb_tool command chain, headless, to edit volumes and meshes without writing C++.

- Source: https://github.com/AcademySoftwareFoundation/openvdb/blob/f28614d90ce02736865e5db1da10b931f78e67a3/openvdb_cmd/vdb_tool/examples/EXAMPLES.md
- First published 2013-04-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/AcademySoftwareFoundation/openvdb)
- Also called: dilate mesh, mesh to level set, vdb_tool

## When to use

A mesh or volume needs offsetting, smoothing, boolean or remeshing through a level set in a headless pipeline.

## Decide

Use vdb_tool chains for standard operations; write C++ or Python only for custom kernels.

## Inputs

A mesh (obj/ply/stl) or .vdb grid, voxel size, operation list.

## Method

Read input; convert mesh to a narrow-band level set at a chosen voxel size; apply dilate, erode, filter or CSG steps; convert back to a mesh or write .vdb; keep the chain as a text file so it reruns.

## Expected artifact

A .vdb grid or remeshed mesh.

## Check

Output mesh is closed and its offset distance matches the requested width within one voxel.

## Failure clue

Voxel size too coarse, so thin features vanish after the round trip.

## Provenance

openvdb_cmd/vdb_tool/examples/EXAMPLES.md ; demos.md

## Links

- part of [OpenVDB](../repo/academysoftwarefoundation--openvdb.md) (`repo:academysoftwarefoundation/openvdb`): method:chain-volume-operations-in-vdb-tool-scripts summary names 'volumes'
- uses [OpenVDB](../tool/openvdb.md) (`tool:openvdb`): method:chain-volume-operations-in-vdb-tool-scripts provenance names 'openvdb'
- verifies [OpenVDB volume](../format/vdb.md) (`format:vdb`): method:chain-volume-operations-in-vdb-tool-scripts summary names 'vdb'
