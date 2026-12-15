<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-script in every production kind

`render-studio-script` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/anime-studio.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md` | Script and story | Write the script or treatment to time. Out: script with timings. | `story.compile`, `audio.speak`, `media.probe` | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break |
| `docs/pipelines/motion-graphics.md` | Script and copy | Write the voiceover or on-screen copy to time. Out: script, on-screen copy. | `audio.speak`, `media.probe` | copy approved by the client; a scratch read (audio.speak) timed by media.probe fits the runtime |
| `docs/pipelines/documentary-explainer.md` | Script | Write the narration to time. Out: script. | `audio.speak`, `media.probe` | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; every fact checked against its source |
| `docs/pipelines/data-infographic.md` | Story | Find the finding and write the story and chart list. Out: story, chart list. | `sandbox.run` | editor approves the angle; every figure the story claims is recomputed by the analysis script (sandbox.run) |
