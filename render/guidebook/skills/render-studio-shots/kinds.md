<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-shots in every production kind

`render-studio-shots` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md` | Compositing | Combine passes into the final frame and match shots to each other. Out: final frames. | `ffmpeg.run`, `video.grade_match`, `matte.render` | final frame gate: measure.visual within tolerance; the shot is approved in dailies |
| `docs/pipelines/hand-drawn-2d.md` | Compositing and camera | Stack cels over backgrounds, add camera moves and effects, and render the shot. Out: final frames. | `ffmpeg.run`, `puppet.render`, `video.steady_style` | shot approved in dailies |
| `docs/pipelines/anime-studio.md` | Photography and compositing (satsuei) | Composite frames over backgrounds with camera work, glow, blur and light effects. Out: composited cuts. | `ffmpeg.run`, `image.anime_fx`, `video.steady_style` | cut checked in rushes |
| `docs/pipelines/cut-out-2d.md` | Backgrounds and compositing | Place animated puppets over backgrounds with camera moves. Out: final frames. | `ffmpeg.run`, `svg.render` | shot approved in dailies |
| `docs/pipelines/product-viz.md` | Render and compositing | Render passes and composite. Out: final frames. | `blender.render`, `ffmpeg.run` | product colour within tolerance of the reference |
