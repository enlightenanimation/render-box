# Per-effect ablation pixel diff

Verifier · `verifier:per-effect-ablation-pixel-diff`

Render a frozen state at a fixed sample time, switch each effect off in turn and count changed logical pixels; also require zero changed pixels outside the effect mask and report FPS from a real window separately from recording rate.

- Source: https://github.com/winkidney/pixel-art-water-vfx-demo/blob/ed07ad1e7790f2e3aa8f3b13c212928d58d64321/docs/validation.md
- Also called: changed pixel count, effect ablation, parameter coverage audit

## Links

- part of [pixel-art-water-vfx-demo](../repo/winkidney--pixel-art-water-vfx-demo.md) (`repo:winkidney/pixel-art-water-vfx-demo`): read in winkidney/pixel-art-water-vfx-demo at ed07ad1e7790: docs/README.md, docs/legacy-prototype.md, docs/references.md and 6 more
- uses [godot](../tool/godot.md) (`tool:godot`): read in winkidney/pixel-art-water-vfx-demo at ed07ad1e7790: docs/legacy-prototype.md names 'godot'
