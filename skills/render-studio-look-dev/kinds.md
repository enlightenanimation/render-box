<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-look-dev in every production kind

`render-studio-look-dev` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md` | Design and look development | Design characters, sets and the look, and prove the look on one frame. Out: character and set designs, style frame, palette. | `image.edit`, `material.synth`, `blender.preview` | look lock: the style frame is approved and its palette and values are written down |
| `docs/pipelines/hand-drawn-2d.md` | Ink and paint | Fill each drawing with the colour model's flat colours and shadow tones. Out: painted cels with alpha. | `image.palette_lock`, `image.shadow_threshold`, `image.edit` | colour gate: every fill is a colour-model colour (image.palette_lock) |
| `docs/pipelines/anime-studio.md` | Character and colour design | Set model sheets and the colour script that every cut follows. Out: model sheets, colour designs. | `image.edit`, `image.palette_lock` | design lock by the director |
| `docs/pipelines/anime-studio.md` | Colour and finishing (shiage) | Paint frames to the colour design. Out: painted frames. | `image.palette_lock`, `image.shadow_threshold` | colour check against the colour design |
| `docs/pipelines/motion-graphics.md` | Style frames | Design two to four finished frames that fix the look. Out: style frames. | `svg.render`, `image.edit`, `typst.compile` | client picks a direction |
| `docs/pipelines/game-art.md` | Concept and style guide | Design the characters, tiles and UI against the spec. Out: concept sheet. | `image.edit`, `image.pixel_clean` | concept approved |
