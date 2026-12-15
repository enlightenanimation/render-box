# Worked source: Game trailer and store capsule, smallest useful version

Written, not run. A 30-second trailer cut from one gameplay capture on the bar lines of a supplied track, with three title cards and a logo card. The capsule image is the next layer.

World files: `plan.py`, `capture.mp4` and `music.wav` (supplied), `cards/` (four short `web.capture` pages: three title cards of at most four words, one logo and date card, built like the lower third in the channel example).

Calls in order:
1. `media.evidence` with `source: capture.mp4`: scene changes in `out/cuts.json`, frames in `out/frames.tar` to look at.
2. `sandbox.run`, `runtime: bash`, a three-line entry that runs `/opt/tools/ml/bin/python` with Beat This! (`dbn=False`) on `music.wav` and writes `out/beats.json`.
3. `sandbox.run`, `runtime: python`, `entry: plan.py`, `argv: ["in/cuts.json", "in/beats.json"]`.
4. `web.capture` for the four cards, started together.
5. `media.concat` with the params in `out/concat_params.json` (it sets 1920x1080; the default would be vertical).
6. `mix.build` with a `.mix.json` holding `music.wav` on the music lane, profile social; then `ffmpeg.run` to put `mix.wav` on the picture.
7. `measure.cuts` with the plan in `out/cuts_plan.json`.

The three checks: every planned cut found within 2 frames (`measure.cuts`); gameplay on screen at 0 to 3 s (the first clip's input is the capture); loudness inside the social window (`mix.build` metrics).

Unverified: the key names inside `media.evidence`'s `cuts.json`; Beat This!'s Python call; whether `media.concat` keeps each clip's own sound when a music mix replaces it later.
