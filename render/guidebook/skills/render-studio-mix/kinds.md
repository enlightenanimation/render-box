<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-mix in every production kind

`render-studio-mix` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/anime-studio.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md`, `docs/pipelines/commercial.md`, `docs/pipelines/documentary-explainer.md`, `docs/pipelines/product-viz.md` | Voice, score, effects and mix | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. Out: dialogue stems, score, effects, final mix. | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) |
| `docs/pipelines/motion-graphics.md` | Music, voice and sound design | Lay the track, voice and effects to picture and mix. Out: mix. | `audio.speak`, `sound.design`, `mix.build`, `audio.loudness` | loudness at the platform target (audio.loudness) |
| `docs/pipelines/live-action-film.md` | Sound and mix | Edit dialogue, add music and effects and mix to the delivery's loudness target. Out: dialogue, music and effects stems, master mix. | `mix.build`, `audio.loudness`, `sound.cues` | mix gate: loudness and true peak at the delivery target (audio.loudness) |
| `docs/pipelines/game-cinematics.md` | Mix | Mix voice, music and effects to the target. Out: mix. | `mix.build`, `audio.loudness` | loudness and true peak at the target (audio.loudness) |
