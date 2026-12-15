<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-brief in every production kind

`render-studio-brief` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/anime-studio.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md` | Brief and premise | Fix what is being made, for whom, at what length and with what constraints, and the idea in one line. Out: brief.json, premise. | none | brief lock: every constraint named and measurable |
| `docs/pipelines/motion-graphics.md` | Brief | Fix the message, audience, length, formats and brand rules. Out: brief.json. | none | brief signed off by the client |
| `docs/pipelines/vfx-shot.md` | Breakdown and shot naming | Decide which shots need an effect and how, and give each a name every later file carries. Out: shot list: names, method, frame ranges. | `media.probe`, `media.evidence`, `measure.cuts` | every shot has one name, one method, one range |
| `docs/pipelines/game-cinematics.md` | Shot plan | Decide every shot before building: route (in-engine or pre-rendered), frames, what it shows and its triggers. Out: cut plan: shots, route, frame ranges, triggers. | `story.compile`, `interactive.play` | every shot has a route, a range and an owner |
| `docs/pipelines/commercial.md` | Brief and creative | Fix the product facts, claims, audience, lengths and the idea. Out: creative treatment, brief.json. | none | client approves the treatment |
| `docs/pipelines/print-editorial.md` | Brief and content | Fix format, page count, content and print specification. Out: brief, flatplan. | none | flatplan approved |
