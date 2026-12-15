<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-edit in every production kind

`render-studio-edit` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/anime-studio.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md`, `docs/pipelines/commercial.md`, `docs/pipelines/documentary-explainer.md`, `docs/pipelines/archviz.md`, `docs/pipelines/product-viz.md` | Edit and conform | Replace the animatic piece by piece with finished shots and lock the cut. Out: locked cut (EDL or timeline), picture-lock movie. | `media.concat`, `video.transition`, `measure.cuts` | picture lock: measure.cuts matches the cut list and the runtime |
| `docs/pipelines/live-action-film.md` | Edit | Cut the film in rounds to a picture lock. Out: edit rounds, cut list, picture lock. | `media.concat`, `video.transition`, `measure.cuts` | picture lock: measure.cuts matches the cut list and the runtime; the owner signs the lock |
| `docs/pipelines/game-cinematics.md` | Edit | Cut the shots to the plan and lock picture. Out: locked cut. | `media.concat`, `measure.cuts` | picture lock: measure.cuts matches the plan |
| `docs/pipelines/music-video.md` | Beat-synced edit | Cut to the track's beats and sections. Out: locked cut. | `music.beats`, `measure.cuts`, `media.concat` | cuts land on beats within one frame (measure.cuts) |
