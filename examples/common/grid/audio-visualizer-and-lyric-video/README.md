# Worked source: smallest useful audio visualizer

Written, not run. `sandbox.run` (bash entry `analyse.sh`) writes per-frame features; `web.capture` renders `index.html`, which reads them by frame number; `ffmpeg.run` muxes the untouched track (`media.join` only joins parts end to end); a second `sandbox.run` runs `follow_check.py`. `recipe.json` lists the calls.

The three checks (`follow_check.py` output, thresholds are proposals):
1. `correlation` at least 0.6 between bar-area brightness and loudness.
2. `lag_frames` within one frame of zero.
3. `rest_motion` under 0.5 grey levels a frame on silent frames.

For lyrics, add word times (from `audio.transcribe` today) as a second data file and draw lines in the same `draw(t)`; check them with `measure.layout`.

Unverified: whether a root without child compositions is accepted. The timeline form is copied from the `render-box-pages` skill.
