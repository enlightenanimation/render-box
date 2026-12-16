# Pen-and-ink and engraving: first test source

Runs with `glsl.render` on a CPU machine: `{"shader":"hatch.frag","width":512,"height":512,"still":true}`; the output is `out/frame.png`. Not run.

What it draws: a sphere shaded by three hatch directions that switch on as tone falls (thresholds 0.70, 0.45, 0.20), line width growing with darkness, an 8 px pitch, a hatched cast shadow and a 2 px contour, in ink on paper.

The three checks:
1. `media.probe`: `out/frame.png` is 512 by 512.
2. `measure.visual` against the same shader with `SPACING` 16.0, `expect: changed`, `min_changed` 0.05: the pitch is honoured.
3. `measure.visual` against a second run of the same shader, `expect: same`, `min_ssim` 0.999: the software renderer is deterministic.

Unverified: whether `glsl.render` wants the `#version` line left out (it is here, as for Shadertoy-style shaders).
