<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-storyboard in every production kind

`render-studio-storyboard` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md`, `docs/pipelines/music-video.md` | Storyboard | Draw every shot's framing, action and timing. Out: board frames per shot. | `board.from_previs`, `svg.render`, `image.edit` | board gate: one frame per shot, the slide question passes (render-studio-frames-are-film) |
| `docs/pipelines/anime-studio.md` | Storyboard (e-konte) | Draw the cut-numbered storyboard with action, dialogue and seconds per cut. Out: e-konte with cut numbers and timings. | `board.from_previs`, `image.edit` | board lock: every cut numbered and timed |
| `docs/pipelines/motion-graphics.md` | Storyboard | Lay out every beat as frames with transitions noted. Out: board. | `svg.render` | board approved |
| `docs/pipelines/commercial.md` | Script and boards | Write the script to the lengths and board every shot. Out: script, storyboard. | `board.from_previs`, `svg.render` | client and legal approve the board |
| `docs/pipelines/documentary-explainer.md` | Storyboard | Board each narration beat. Out: board. | `svg.render`, `image.edit` | board approved |
