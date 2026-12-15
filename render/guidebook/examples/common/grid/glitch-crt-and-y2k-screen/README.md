# Worked source: Glitch, CRT and Y2K screen, first test

Runs with `glsl.render` (`shader: crt.frag`, `width` 512, `height` 384, `seconds` 2, `fps` 30). Written, not run.

What the three checks measure:
1. `media.probe`: 512 by 384 and 60 frames.
2. `measure.visual` between two runs of the same call: identical frames, because noise is seeded from the frame number.
3. `measure.visual` of frame 1 against frame 30: similarity under 0.98, because the white bar moves.

Limits known from the operation's row: one pass and no input video, so glow is approximated and a real clip cannot be fed in; for footage, run the same maths over frames in `sandbox.run`.
