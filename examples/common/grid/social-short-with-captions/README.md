# Social short with captions, smallest useful version

One 20-second vertical clip from a longer recording: cut on transcript gaps, captioned word by word, loudness set for social.

Files: `cuts.py` (chooses the keep ranges from the transcript), `captions.html` (same page as the presenter example), `recipe.yaml`.

Runs with: `audio.transcribe`, `sandbox.run` (the script), `media.concat`, `web.capture`, `mix.build`, then `measure.cuts`, `measure.layout`, `sound.measure`.

The three checks: first cut before 1.5 s and no gap over 0.5 s (`measure.cuts` plus the transcript); captions inside the safe zone (`measure.layout`); -14 LUFS within 1 (`sound.measure`).

Written, not run.

Round seven: recipe parameters verified with render_ops. `media.concat` takes the ranges as `clips` with `in_s` and `out_s` and pads to 9:16 rather than cropping.
