# webgpu-virtual-mesh

Source repository · `repo:ericflo/webgpu-virtual-mesh`

Nanite-style virtualized geometry in WebGPU: streams only the triangle clusters needed for current camera pixels from static files into a bounded GPU arena, with a watertight cluster LOD hierarchy; no backend.

- Source: https://github.com/ericflo/webgpu-virtual-mesh
- Pinned at: 563e2b04bdfeeb52ebbcc7da6d061f2a433a4167
- Licence: Apache-2.0
- Also called: cluster LOD streaming, nanite webgpu, virtual geometry

## Links

- alternative to [meshoptimizer](../tool/meshoptimizer.md) (`tool:meshoptimizer`): meshoptimizer simplifies meshes offline; this streams cluster LOD at view time for huge meshes
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`)

## Linked from

- [Solstice](samg-coder--solstice.md) (`repo:samg-coder/solstice`) alternative to this
- [WebGPU virtual geometry capture bench](../verifier/webgpu-virtual-geometry-capture-bench.md) (`verifier:webgpu-virtual-geometry-capture-bench`) part of this
