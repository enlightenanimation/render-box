# glsl.render

Render Box operation · `op:glsl.render`

A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style (mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution).

- Source: ops.py (OPS['glsl.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fragment shader, glsl.render, shader animation, 片元着色器

## Guidance

A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style (mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution). Writes out/shader.mp4, or out/frame.png at t=0 with still. Defaults 1080x1920, 4 s, 30 fps. This image's default video is H.264 (x264) with AAC in MP4. This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Linked from

- [GLSL](../format/glsl.md) (`format:glsl`) uses this
- [glsl-studies](../repo/gokayfem--glsl-studies.md) (`repo:gokayfem/glsl-studies`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
