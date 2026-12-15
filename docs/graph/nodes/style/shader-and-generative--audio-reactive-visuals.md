# Audio-reactive visuals

Style · `style:shader-and-generative/audio-reactive-visuals`

Shader inputs driven by band energies and beats from the track, smoothed 100 to 200 ms. Route: sandbox.run (librosa) > glsl.render (uniforms baked per frame). Reference: https://github.com/pygfx/shadertoy

- Source: docs/index/grid-sublooks.jsonl:137
- Also called: music visualizer shader, vj loops
- 'vj loops' also names, in rank order: `skill:render-box-vj-loop-set`

## Links

- part of [Shader and generative](shader-and-generative.md) (`style:shader-and-generative`): docs/index/grid-sublooks.jsonl:137
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`): style:shader-and-generative/audio-reactive-visuals summary names glsl.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): style:shader-and-generative/audio-reactive-visuals summary names sandbox.run
