<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-voice in every production kind

`render-studio-voice` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/game-cinematics.md` | Voice | Record or synthesise the lines and pick takes that fit the locked timing. Out: picked takes. | `audio.speak` | line lengths fit the locked timing |
| `docs/pipelines/documentary-explainer.md` | Voice | Record or make the narration; it sets the timing of every scene. Out: narration track. | `audio.speak`, `audio.align`, `audio.loudness` | line check: every scripted line is spoken (audio.line_check) |
