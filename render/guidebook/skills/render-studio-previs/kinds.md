<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-previs in every production kind

`render-studio-previs` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/vfx-shot.md` | Previs | Block cameras and timing for the effect before the build. Out: previs cameras and clay frames. | `previs.render`, `blender.preview` | framing and timing approved |
| `docs/pipelines/led-wall-virtual-production.md` | Visualisation and techvis | Plan every setup in the virtual set and prove each camera move, position and lens fits the real stage. Out: scout frames, techvis per setup, techvis animatic. | `board.from_previs`, `previs.render`, `blender.preview`, `splat.camera_path` | every setup fits the stage and the wall |
| `docs/pipelines/game-cinematics.md` | Previs | Block cameras and timing and lock the timing. Out: blocking cameras and timing. | `previs.render`, `blender.preview` | framing and timing approved; timing locked |
