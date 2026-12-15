# Stage 2, `vad`: the virtual art department builds wall content

**For.** Turn approved designs into camera-ready environments that hold their frame rate on the wall. **Takes**
`scope.json`, art direction, the style page. **Hands to** `visualisation` and `ingest`.

**Make.**
- Look first through `render-studio-look-dev` (colour script, sheets); then the environment as a Blender scene or
  a GLSL world, built by script from a declared layout (metres, Z up, the wall's position marked).
- Levels of detail: full detail where the camera's inner frustum will look, reduced detail for the outer wall that
  only lights the set; distant layers as cards or matte paintings (`matte.render`).
- Scanned places: `splat.train` from a capture, or `image.lift_to_splat` for one still and its depth.
- `perf.json`: frame time per environment at the processor's input resolution, measured.

**Operations.** `blender.preview` then `blender.render` (`resolution_x`, `resolution_y` at the wall's input size);
`glsl.render` for a shader-driven sky or abstract world; `procgen.terrain` for landscapes; `matte.render` for
painted distance; `splat.train`, `image.lift_to_splat`; `measure.text_match` against the art direction's words as a
first screen, then look.

**Settings.** Render size equals the processor's input, not the camera's; frame rate equals the shoot's.

**Check.** Every stakeholder note from the last version answered or rejected with a reason; measured frame time
within the budget for the shoot's rate (for 24 fps, under 41.6 ms a frame) on the stated hardware, or the
environment is pre-rendered and played as 2D.

**The world holds** the scene scripts, the layout, `perf.json`.

**Usual failures.** Frame rate tested only late and failing on the stage; detail spent where the camera never looks;
content built at camera size, so the processor rescales it.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I make Gaussian splats from a capture?" "How do I paint a distant background card?"

**Sources.** Studio: Epic Virtual Production Field Guide (art department takes designs to real-time); Unreal in-camera
VFX best practices (profiling on stage hardware, levels of detail); Netflix (production designer decides physical
against wall). See [../SOURCES.md](../SOURCES.md).
