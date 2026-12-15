# Sculpt SDF solids in code and bake them into pixel-art Gaussian splats

Method · `method:sculpt-sdf-solids-and-bake-them-into-pixel-art-gaussian-splats`

Write a scene as a seeded JS/JSON build function that unions and subtracts signed-distance primitives with palette material indices, bake the solid to splats, and render the same world headless on CPU or in WebGL.

- Source: https://github.com/siliconjungle/shapeshift-labs-ink-studio/blob/3f5b5d879dc37455867524953a4eafda1feb2f53/README.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/siliconjungle/shapeshift-labs-ink-studio)
- Also called: code-sculpted scene, ink studio, pixel art splats, sdf sculpt, signed distance modelling
- 'pixel art splats' also names, in rank order: `method:write-gaussian-splats-from-sdfs-and-pixelate`, `repo:cobanov/pixelart-gaussiansplat`

## When to use

A stylised 3D scene or prop must be authored by a model as code, rendered headless, and stay editable.

## Decide

Use SDF primitives with boolean subtraction and per-primitive palette ramps instead of meshes; bake once, then animate or simulate the baked world.

## Inputs

Seed, small indexed palette, list of primitives (box, ball, ground) with sizes, resolution and negative flags, camera target/distance/pitch/yaw.

## Method

Export a module returning {id, name, seed, build(seed)}. Inside build make a builder from seed and palette, add primitives (mark carved ones negative), call bake, and finish with camera, detail and dither settings. Render a frame with the CLI at a chosen time, compare to a stored baseline snapshot, export GLB when a mesh is needed.

## Expected artifact

A seeded scene module, a rendered PNG per time, optional GLB export.

## Check

Re-render with the same seed and time and compare against the snapshot baseline; carved regions show as holes in the silhouette.

## Failure clue

Resolution too coarse for thin parts, a negative primitive left positive, palette ramp indices outside the palette.

## Provenance

siliconjungle/shapeshift-labs-ink-studio README.md (First sculpted scene) and examples/ @3f5b5d8

## Links

- part of [shapeshift-labs-ink-studio](../repo/siliconjungle--shapeshift-labs-ink-studio.md) (`repo:siliconjungle/shapeshift-labs-ink-studio`): method:sculpt-sdf-solids-and-bake-them-into-pixel-art-gaussian-splats provenance names 'siliconjungle shapeshift labs ink studio'
- uses [Gaussian splat PLY](../format/gaussian-ply.md) (`format:gaussian-ply`): read in siliconjungle/shapeshift-labs-ink-studio at 3f5b5d879dc3: README.md names 'gaussian ply'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:sculpt-sdf-solids-and-bake-them-into-pixel-art-gaussian-splats method names 'glb'
- uses [node](../tool/node.md) (`tool:node`): read in siliconjungle/shapeshift-labs-ink-studio at 3f5b5d879dc3: README.md names 'node'
