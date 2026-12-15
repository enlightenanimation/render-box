# Build named voxel scenes and export GLB and VOX

Method · `method:build-named-voxel-scenes-and-export-glb-and-vox`

Author an original voxel environment or asset kit with named objects (buildings, terrain, props), keep approved objects intact during targeted revisions, and export GLB and VOX.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/voxel-worlds/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: asset kit, magicavoxel vox, voxel
- 'asset kit' also names, in rank order: `method:generate-asset-kit-sheets-from-a-catalog-never-hand-edit-generated`
- 'magicavoxel vox' also names, in rank order: `format:vox`
- 'voxel' also names, in rank order: `style:low-poly-voxel-and-ps1-retro`

## When to use

A brief asks for a stylised 3D environment or modular kit.

## Decide

Name every meaningful object so revisions can target it.

## Inputs

Brief, scale, existing VOX assets.

## Method

Edit world/project.json and source; build; revise only named targets; export GLB and VOX; check walkable spaces.

## Expected artifact

GLB and VOX files plus offline studio.

## Check

Named objects present after revision; export loads.

## Failure clue

Revisions rebuilding approved objects, unnamed meshes.

## Provenance

github.com/autonomous-ai/openharness store/agents/voxel-worlds

## Links

- implements [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:build-named-voxel-scenes-and-export-glb-and-vox summary names 'glb'
- implements [VOX](../format/vox.md) (`format:vox`): method:build-named-voxel-scenes-and-export-glb-and-vox summary names 'vox'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:build-named-voxel-scenes-and-export-glb-and-vox provenance names 'autonomous ai openharness'
