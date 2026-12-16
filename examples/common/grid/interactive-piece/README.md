# Interactive piece: smallest useful version (written, not run)

Files: `index.html` (the whole game: state, step, draw, test surface) and `make_script.py` (computes a winning input script for a seed).

Recipe, in order:
1. `web.snapshot` on `index.html`: the first frame with no input is not blank.
2. `sandbox.run` (`runtime` python, `entry` make_script.py, no arguments): writes `input_script.json`.
3. `sandbox.run` (`runtime` bash) to zip `index.html` into `build.zip`.
4. `interactive.play` with the project zip, engine web, `input_script`, `policy` script and `seed` 1. Read `out/metrics.json`.
5. `image.sheet` of the checkpoint pictures for review.

Acceptance: determinism holds between the op's two runs; no softlock and no runtime error; `score` equals 3 and `goal` is true at the last tick; the missed count is 0.

Settled by the live op row (13 Dec): the script form is `studio.input_script.v1` (`fps`, `ticks`, `inputs`, `milestones`, `goal`, `assertions`, `checkpoints`), reports are `out/play.json` and `out/metrics.json`, and the player drives the page's clock and `Math.random`. Unconfirmed: the JavaScript and Python generators must produce the same numbers, which is the first thing the run would show (a mismatch appears as a missed dot). `python3 -m py_compile` passed on the script; nothing else was executed.
