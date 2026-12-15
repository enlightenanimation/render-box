# Stream a GLB as nested progressive layers over HTTP byte ranges

Method · `method:stream-a-glb-as-nested-progressive-layers-over-byte-ranges`

Pack a model so layer 0 is a complete skinned GLB and later layers refine it in place, served as one static file over HTTP Range, with a deep check that the result equals the source.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/avatar-stream/plugins/avatar-stream/skills/avatar-stream/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: byte range streaming, level of detail streaming, progressive glb

## When to use

A large avatar must show within the first tens of kilobytes and refine while it loads.

## Decide

Layer levels as triangle-count fractions; base texture size small; plain static hosting with Accept-Ranges and CORS.

## Inputs

Source GLB; level fractions.

## Method

Pack; inspect bytes and triangles per layer; verify hashes and deep-replay equality; serve; load the base immediately and apply layers as they arrive; bench time-to-first-frame against a plain fetch.

## Expected artifact

One progressive container whose layer 0 is a standalone GLB.

## Check

Deep verify proves the final surface matches the source; layer 0 extracts as a valid GLB.

## Failure clue

Refinement failures across origins mean missing Range or CORS headers.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/avatar-stream/plugins/avatar-stream/skills/avatar-stream/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:stream-a-glb-as-nested-progressive-layers-over-byte-ranges provenance names 'nirholas three ws'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:stream-a-glb-as-nested-progressive-layers-over-byte-ranges summary names 'glb'
