<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-story-bible in every production kind

`render-studio-story-bible` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md` | Story bible | Write down the world, characters and rules the whole crew works from. Out: story bible. | `story.compile` | bible lock: story.compile walks every path with no continuity break in out/report.json |
