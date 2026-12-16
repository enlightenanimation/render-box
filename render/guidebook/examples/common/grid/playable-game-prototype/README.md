# Playable game prototype: smallest source-only world (written, not run)

The world is every file here except this README: `index.html`, `src/look.md`, `src/pack.sh`, `src/win.input.json`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `web.snapshot` (`at` 0): the first frame, with the player and three coins.
2. `sandbox.run` (`runtime` bash, `entry` src/pack.sh): writes `out/build.zip`.
3. `interactive.play` (`project` the zip, `engine` web, `policy` script, `input_script` src/win.input.json, `seed` 1): read `out/metrics.json` and `out/play.json`.
4. `interactive.play` again with `policy` random and `runs` 8: looks for softlocks and runtime errors.
5. `image.sheet` of the checkpoint pictures.

Acceptance: the scripted run reaches `won` by tick 150 (the player covers 280 px at 2 px a tick, 140 ticks); both runs' hashes agree; the random runs report no runtime error.

Unconfirmed: `interactive.play` takes a zip, which a source-only world cannot hold: here the recipe's own op is the first-frame snapshot and the play calls run as plain calls on the packed zip (a request to accept a world's sources is filed); whether `zip` is in the bash runtime; where `sandbox.run` puts `out/`.
