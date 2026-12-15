# Dither, halftone, ASCII and 1-bit: first test (written, not run)

Runs with `sandbox.run` (`runtime` python, `entry` dither.py).

The three checks, written to `out/report.json`:
1. Every PNG frame holds exactly two colours.
2. A strip that does not change in the scene is identical in all 60 frames, so the pattern is fixed to the screen.
3. After H.264 4:2:0 encoding, at least 95% of a sampled frame's pixels are still within a small distance of the two tints. This settles the open question about encoding.

Unconfirmed: the ray-cast cube was not rendered, so its framing may need adjusting; `libx264` being the encoder on the image's ffmpeg; the 48-level distance threshold is a first guess.
