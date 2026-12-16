<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-layout in every production kind

`render-studio-layout` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md` | Layout | Place cameras, sets and characters for every shot and settle lenses and staging. Out: layout scene per shot, camera. | `previs.render`, `blender.preview` | layout gate: framing matches the board; the layout playblast replaces the board in the edit |
| `docs/pipelines/hand-drawn-2d.md` | Layout and backgrounds | Draw each shot's layout (field, camera moves, character positions) and paint its background. Out: layout drawings, painted backgrounds. | `image.paint`, `image.watercolour`, `image.perspective` | layout gate: field and camera path match the animatic |
| `docs/pipelines/anime-studio.md` | Layout | Draw each cut's layout: frame, characters, background guide and camera work. Out: layout sheets per cut. | `image.perspective` | layout check by the animation director |
| `docs/pipelines/anime-studio.md` | Art and backgrounds | Paint the backgrounds from the background guides. Out: background paintings. | `image.paint`, `image.watercolour` | art director approves the art board, then each background |
| `docs/pipelines/archviz.md` | Cameras and paths | Set eye-level cameras and the walkthrough path. Out: cameras, path. | `previs.render`, `blender.preview` | client approves the views |
