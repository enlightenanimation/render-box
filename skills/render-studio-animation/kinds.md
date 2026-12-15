<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-animation in every production kind

`render-studio-animation` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md` | Animation | Animate the performances shot by shot: blocking, splining, polish. Out: animated shot scenes, playblasts. | `motion.retarget`, `motion.spring`, `video.mocap`, `blender.preview`, `measure.motion` | animation dailies: the director approves blocking, then final |
| `docs/pipelines/hand-drawn-2d.md` | Key animation | Draw the key poses and breakdowns that carry the acting, with timing charts. Out: rough key drawings, timing charts (exposure sheet). | `svg.strokes`, `image.boil`, `puppet.render` | rough test reviewed in dailies (pencil test) |
| `docs/pipelines/hand-drawn-2d.md` | Clean-up and in-betweens | Trace the keys to the final line and draw the in-betweens on the timing charts. Out: clean line drawings for every frame. | `svg.strokes` | line test: no line jumps; frame count matches the exposure sheet |
| `docs/pipelines/anime-studio.md` | Key animation (genga, second key) | Draw key frames on the layout, then a second-key pass to settle line and model. Out: key frames, timing sheet. | `svg.strokes`, `image.anime_fx` | animation director check on model and acting |
| `docs/pipelines/anime-studio.md` | In-betweens (douga) | Draw the in-betweens and clean line for every frame. Out: clean frames. | `svg.strokes` | in-between check: frame count matches the timing sheet |
| `docs/pipelines/cut-out-2d.md` | Animation | Pose and key the puppets to the voice and the animatic. Out: animated scenes. | `puppet.render`, `audio.align`, `motion.spring` | animation dailies; lip sync checked against the dialogue (audio.dialogue_time) |
| `docs/pipelines/stop-motion.md` | Shoot frame by frame | Animate and photograph one frame at a time on 1s or 2s; in Render Box, render on stepped time with handmade jitter. Out: frame sequences per shot. | `motion.step`, `image.boil`, `blender.render` | frame test reviewed at the end of each shot day |
| `docs/pipelines/vfx-shot.md` | Assets and animation | Build models, rigs, matte paintings and caches, and animate them against the solved camera. Out: models, rigs, caches, matte paintings. | `rig.auto`, `particles.cpu`, `cloth.sim`, `blender.preview` | dailies approval against the solved camera |
| `docs/pipelines/game-cinematics.md` | Performance capture and animation | Give every character its body motion and face for each shot, within the frames previs locked. Out: body motion, face curves, retargeted clips. | `video.mocap`, `motion.retarget`, `motion.match`, `face.from_audio`, `measure.motion` | foot skate, jerk and lip timing measured (measure.motion) |
| `docs/pipelines/product-viz.md` | Cameras and animation | Design the camera moves and product animation. Out: animated scene. | `blender.preview`, `previs.render`, `liquid.surface` | client approves the moves |
