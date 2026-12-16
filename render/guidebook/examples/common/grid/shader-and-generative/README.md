# Shader and generative: first test (written, not run)

Runs with `glsl.render` (`shader` loop.glsl, `fps` 30, `width` 512, `height` 512, `seconds` 2.04, which gives 61 frames so that frame 60 is t = 2.0). Output is `out/shader.mp4`.

The three checks:
1. `media.probe` reads 61 frames at 512 by 512.
2. `measure.visual` between frame 0 and frame 60 is under 0.01: the loop closes.
3. `measure.visual` between frame 0 and frame 30 is above 0.05: it moves.

The job's wall time answers the open question about `glsl.render` speed on the software renderer.

Settled by the live op row (13 Dec): `still` is a boolean that writes `out/frame.png` at t = 0 only, so the seam is checked inside one video. Unconfirmed: the grain term uses `mod(iTime, LOOP)`, and at exactly 2.0 floating-point rounding could pick a different grain frame, which would add up to 3% to check 2 (remove the grain line if so).
