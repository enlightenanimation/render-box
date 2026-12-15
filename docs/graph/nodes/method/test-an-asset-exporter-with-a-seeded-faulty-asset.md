# Test an asset exporter with a seeded faulty asset

Method · `method:test-an-asset-exporter-with-a-seeded-faulty-asset`

Build a character carrying every fault the exporter fixes; assert the fixed export passes the checks and the raw export fails them; export twice from scratch and require byte-identical files.

- Source: https://github.com/SamG-Coder/solstice/blob/7f12a9e7e22088c67099092ba39b46b3bca509d1/tools/blender/tests/run_tests.py
- First published 2026-11-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/SamG-Coder/solstice)
- Also called: Blender export test, GLB checks, byte-identical export, negative control asset

## When to use

An automated Blender-to-engine export cleans up characters (masked faces, shape keys, idle bones, tiny weights, baked materials).

## Decide

A check is trusted only if the unfixed asset fails it and the fixed one passes.

## Inputs

A script that generates the faulty character, the exporter, the checker, headless Blender.

## Method

Generate the faulty character in headless Blender; export with fixes, read back the GLB and assert each repair (faces gone, keys applied, bones kept only by role file, no tiny weights, baked colour/metal/roughness, cut-out only where see-through). Export the same asset without fixes and assert the checks fail. Export a real character twice and compare bytes.

## Expected artifact

Pass/fail lines per expectation and two byte-identical exports.

## Check

Fixed export passes, raw export fails, repeated exports match to the byte.

## Failure clue

Checks pass on the raw export too, so they test nothing.

## Provenance

SamG-Coder/solstice tools/blender/tests/run_tests.py @7f12a9e

## Links

- part of [Solstice](../repo/samg-coder--solstice.md) (`repo:samg-coder/solstice`): method:test-an-asset-exporter-with-a-seeded-faulty-asset provenance names 'samg coder solstice'
- requires [blender](../tool/blender.md) (`tool:blender`): method:test-an-asset-exporter-with-a-seeded-faulty-asset inputs names 'blender'
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:test-an-asset-exporter-with-a-seeded-faulty-asset method names 'glb'
