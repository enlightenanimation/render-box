<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-plate-matchmove in every production kind

`render-studio-plate-matchmove` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/vfx-shot.md` | Camera and lens capture | Record what each camera mode captures and how each lens distorts, so every vendor crops and scales alike. Out: camera mode and lens records. | `media.probe`, `video.frames`, `image.perspective`, `video.camera_solve` | framing chart read back; distortion fitted per lens |
| `docs/pipelines/vfx-shot.md` | Plate turnover | Give every later stage the same plate in one scene-referred space, with the editorial look kept beside it. Out: linear plates, colour record. | `media.probe`, `color.ocio_lut`, `video.grade`, `media.verify` | round trip: the pulled plate matches the editorial proxy |
| `docs/pipelines/vfx-shot.md` | Matchmove | Make a virtual camera that moves as the filmed one did, plus proxy geometry where things touch. Out: solved camera, proxy geometry. | `video.camera_solve`, `video.planar_track`, `video.point_track`, `image.geometry` | solve within its limits and a three-distance stick test holds |
| `docs/pipelines/vfx-shot.md` | Roto and prep | Separate what stays in front and remove rigs, wires, markers and dust. Out: mattes, clean plates. | `video.remove_background`, `video.inpaint`, `image.inpaint`, `video.point_track` | matte edges and clean-plate flicker checked in motion (measure.visual) |
