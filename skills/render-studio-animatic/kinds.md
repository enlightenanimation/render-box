<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-animatic in every production kind

`render-studio-animatic` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md` | Animatic | Cut the boards to the voice and temp sound so the film's timing exists before any shot is made. Out: animatic movie. | `story.compile`, `media.concat`, `measure.cuts` | timing lock: the animatic runs at the target length |
| `docs/pipelines/motion-graphics.md` | Animatic | Time the board to the voice or music. Out: animatic. | `story.compile`, `music.beats`, `measure.cuts` | timing approved |
