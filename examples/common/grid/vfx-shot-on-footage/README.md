# VFX shot on footage: smallest source-only world (written, not run)

The world is every file here except this README: `src/composite.py`, `src/look.md`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `sandbox.run` (`runtime` python, `entry` src/composite.py, `outputs` tree): plate frames, composite frames and `out/report.json`.
2. `image.sheet` of `comp_00`, `comp_08`, `comp_16` and `comp_23` beside the same plate frames.
3. `measure.visual` between a plate frame and its composite (`expect` changed): the element is there.
4. Read `out/report.json`: both `passes` are true before any look at the picture is trusted.

Acceptance: `passes.black` and `passes.grain` are true; on the sheet the disc does not look sharper, cleaner or blacker than the bar in the plate.

Unconfirmed: where `sandbox.run` puts relative `out/` paths and whether `outputs` tree returns them; the script was run once off the service with numpy and Pillow (both passes true, grain ratio near 1.0), never through the op; a real shot also needs tracking and lens distortion, which this practice plate does not have.
