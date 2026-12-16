<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-grade-deliver in every production kind

`render-studio-grade-deliver` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/anime-studio.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md`, `docs/pipelines/commercial.md`, `docs/pipelines/music-video.md`, `docs/pipelines/documentary-explainer.md`, `docs/pipelines/archviz.md`, `docs/pipelines/product-viz.md` | Grade, master and deliver | Grade every shot to one look and write the masters the delivery asks for. Out: graded master, delivery files. | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file |
| `docs/pipelines/motion-graphics.md` | Versions and delivery | Render each aspect ratio, length and language the brief names. Out: delivery files. | `video.reframe`, `media.transcode`, `media.verify` | media.verify passes every version |
| `docs/pipelines/live-action-film.md` | Grade, master and deliver | Grade the conform and write masters, textless versions and the QC report. Out: graded masters, textless, QC report. | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | every check rerun on the delivered bytes (media.verify) |
| `docs/pipelines/vfx-shot.md` | Delivery | Return finished shots that cut in beside the untouched shots and take the same grade. Out: finals, proxies, textless and mattes. | `video.alpha`, `media.transcode`, `measure.grain`, `media.verify` | every final checked against the show's delivery list (media.verify) |
| `docs/pipelines/game-cinematics.md` | Grade and deliver | Grade and deliver the movie or the in-engine build's capture. Out: delivered movie. | `video.grade`, `media.transcode`, `media.verify` | every check rerun on the delivered bytes (media.verify) |
| `docs/pipelines/data-infographic.md` | Animation and delivery | Animate and export for each platform. Out: videos, images. | `lottie.render`, `media.transcode`, `media.verify` | media.verify passes |
