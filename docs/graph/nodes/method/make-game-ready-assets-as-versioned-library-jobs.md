# Make game-ready assets as versioned library jobs on one GPU

Method · `method:make-game-ready-assets-as-versioned-library-jobs`

An agent drives a local asset library: generate from prompt or image, edit, upscale, texture, rig, animate and export, where every operation writes a new version and GPU jobs run one at a time.

- Source: https://github.com/sifuintheshell/effigy/blob/e0eb0c038c6311e8d9b34bc9479d5d144b4edff6/CHANGELOG.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/SifuInTheShell/Effigy)
- Also called: asset library, effigy, gpu job queue, image to 3d to rig, versioned asset
- 'effigy' also names, in rank order: `repo:sifuintheshell/effigy`

## When to use

A person wants many game assets (3D, 2D sprites, materials) made and iterated locally by an agent.

## Decide

Never overwrite: each op returns a new version in a tree; reuse existing textures/assets before generating; serialize GPU work behind one lock.

## Inputs

Prompt or reference image; asset kind; target export format.

## Method

1) Search the library for reusable assets/materials. 2) Generate concept candidates, pick one. 3) Convert to mesh, retopologize/bake, texture. 4) Rig and animate (Blender ops in a separate process). 5) Inspect material slots and map roles; edit textures as their own assets. 6) Export; every step recorded as a version.

## Expected artifact

A version tree per asset ending in an exported GLB/sprite sheet.

## Check

Each version opens; exports validate; job log shows one GPU job at a time.

## Failure clue

VRAM exhaustion from concurrent jobs; edits lost by overwriting a version.

## Provenance

sifuintheshell/effigy mcp/SKILL.md; docs/research/

## Links

- part of [Effigy](../repo/sifuintheshell--effigy.md) (`repo:sifuintheshell/effigy`): method:make-game-ready-assets-as-versioned-library-jobs provenance names 'sifuintheshell effigy'
- requires [blender](../tool/blender.md) (`tool:blender`): method:make-game-ready-assets-as-versioned-library-jobs method names 'blender'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:make-game-ready-assets-as-versioned-library-jobs expected_artifact names 'glb'
