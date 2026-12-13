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

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Khronos OpenGL ES Shading Language 3.00 specification](https://registry.khronos.org/OpenGL/specs/es/3.0/GLSL_ES_Specification_3.00.pdf) · Reviewed 2026-12-12 · For glsl.render, use fragment coordinates and the known viewport to derive the expected pixel location of the moving disc.
  **Limit** · Resolve vertical orientation and pixel-center conventions before scoring. Separate spatial error from an off-by-one frame clock.
- [Khronos WebGL 2 context and shader pipeline](https://registry.khronos.org/webgl/specs/latest/2.0/) · Reviewed 2026-12-12 · glsl.render compiles a fragment shader on WebGL 2 with a worker vertex shader. It accepts GLSL ES 3.00 or wraps a Shadertoy mainImage entry.
  **Limit** · Other declared versions are refused. The wrapper does not provide the complete Shadertoy runtime or arbitrary GPU features.
