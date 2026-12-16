# Talking presenter: smallest source-only world (written, not run)

The world is every file here except this README: `src/look.md`, `src/script.json`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `audio.speak` with the recipe's parameters: two takes of the three lines.
2. `audio.transcribe` on each take: word times, and the check that every script word was said.
3. `media.verify` on the chosen take: length and loudness facts.
4. Only then the picture: a presenter built with `human.build`, staged with `previs.render`, with mouth and face driven from the chosen take.

Acceptance: one take passes all three checks; no line starts within 0.25 s of the previous line's end; the transcript's words equal the script's.

Unconfirmed: how takes are named in the outputs; whether a per-line `seed` overrides the call's; the face-from-audio step is named here only as the next stage, and its operations are in the skill, not in this world.
