<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-review in every production kind

`render-studio-review` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md`, `docs/pipelines/hand-drawn-2d.md`, `docs/pipelines/anime-studio.md`, `docs/pipelines/cut-out-2d.md`, `docs/pipelines/stop-motion.md`, `docs/pipelines/music-video.md`, `docs/pipelines/documentary-explainer.md`, `docs/pipelines/archviz.md`, `docs/pipelines/product-viz.md` | Review and dailies | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. Out: notes per shot and version, approvals. | `media.evidence`, `measure.visual` | each version is approved, or noted and sent back, before it feeds the next stage |
| `docs/pipelines/motion-graphics.md` | Client review | Collect client notes per version and track the rounds. Out: notes, approvals. | `media.evidence` | final approval |
| `docs/pipelines/live-action-film.md` | Dailies | Sync sound, apply the dailies look, make editorial and review proxies and report the day. Out: editorial and review proxies, synced sound, report. | `video.grade`, `media.transcode`, `audio.align`, `measure.grade` | technical check and the day's report complete |
| `docs/pipelines/vfx-shot.md` | Dailies and client review | Put work in progress and candidate finals in front of the approver, versioned and noted. Out: review proxies, version notes. | `media.transcode`, `media.concat`, `media.verify` | each version's note complete and marked WIP or FINAL |
| `docs/pipelines/led-wall-virtual-production.md` | Dailies and fix list | Check the day's takes for wall faults and decide whether the next setup or post fixes each. Out: fix list. | `media.evidence`, `video.frames`, `measure.grade`, `video.grade_match` | every take checked for moire, banding and hotspots |
| `docs/pipelines/commercial.md` | Client approvals | Hold the agency and client reviews at board, offline and online. Out: approvals. | `media.evidence` | final client sign-off |
| `docs/pipelines/print-editorial.md` | Proofs | Proof pages and correct. Out: proofs, corrections. | `typst.compile`, `sandbox.run` | signed proof |
| `docs/pipelines/data-infographic.md` | Fact check | Check every number, label and claim against the data. Out: checked graphics. | `measure.chart_truth`, `sandbox.run` | fact check signed |
