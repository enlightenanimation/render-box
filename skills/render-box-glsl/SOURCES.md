# Sources: render-box-glsl

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- This engine's `glsl.render` builder (`worker/tool_run.py`, the same repository): the Shadertoy prelude, the uniforms it sets (`iFrame` as the rounded frame, `iMouse` zero), the plain `#version 300 es` form, the dropped leading `#version 300 es` line of a Shadertoy-form shader and the refusal of any other version (3a270035c), and the glslang compile step.
- GLSL ES 3.00 specification (Khronos), https://registry.khronos.org/OpenGL/specs/es/3.0/GLSL_ES_Specification_3.00.pdf, Khronos specification terms, learn only: which built-ins are undefined for which arguments (`pow` with a negative base, `smoothstep` with edge0 >= edge1), and that `uint(int)` keeps the bit pattern.
- Web Shader Extractor (lixiaolin94/skills), https://github.com/lixiaolin94/skills, MIT per the repo page (LICENSE not confirmed; SKILL.md not read), learn only: the extract, rename, isolate, compare method, and the warning not to re-host shaders taken from other sites.
- Shadertoy, https://www.shadertoy.com/terms, shaders there default to CC BY-NC-SA 3.0 unless the author states otherwise: the reason rule 7 forbids copying or porting them.
- "Hash Functions for GPU Rendering" (Jarzynski and Olano, JCGT 2020), https://jcgt.org/published/0009/03/02/, CC BY-ND 3.0 (not re-checked): integer hashes instead of the `fract(sin())` idiom; the template's star hash is our own multiply-xor on that principle.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **anthropics/skills/skills/algorithmic-art/SKILL.md (Apache-2.0)**, https://github.com/anthropics/skills: notes in `field-notes.md`.
- **swyxio/skills/threejs-procedural-vfx/SKILL.md (MIT)**, https://github.com/swyxio/skills: notes in `field-notes.md`.
- **webgl-noise (MIT)**, https://github.com/ashima/webgl-noise: the `noise` libraries of `glsl.render` (first published 2011-02-22; psrdnoise2D by Stefan Gustavson and Ian McEwan).
- https://github.com/Vidvox/ISF-Files (MIT, read 14 Dec 2026): ISF generators that glsl.render reads directly.
