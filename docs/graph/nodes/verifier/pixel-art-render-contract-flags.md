# Pixel-art render contract flags

Verifier · `verifier:pixel-art-render-contract-flags`

Render a JSON grid or draw spec to a native PNG and nearest-neighbour preview in one command that also checks palette size, binary alpha, single connected component, no isolated pixels and silhouette symmetry.

- Also called: deterministic pixel art, sprite contract check

## Links

- alternative to [Report changed pixels to prove a scoped sprite edit](../method/report-changed-pixels-to-prove-a-scoped-sprite-edit.md) (`method:report-changed-pixels-to-prove-a-scoped-sprite-edit`): checks a whole new asset rather than a scoped edit
- part of [deterministic-pixel-art](../repo/chenamel--deterministic-pixel-art.md) (`repo:chenamel/deterministic-pixel-art`)
- requires [pillow](../tool/pillow.md) (`tool:pillow`)
- verifies [PNG](../format/png.md) (`format:png`)
