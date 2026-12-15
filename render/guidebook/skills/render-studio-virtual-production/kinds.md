<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-virtual-production in every production kind

`render-studio-virtual-production` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/led-wall-virtual-production.md` | Scope | Decide which sequences go on the wall, by which route, and who supplies what. Out: scope record: sequences, route per sequence, owners. | `media.evidence`, `video.frames` | every sequence has a route and an owner |
| `docs/pipelines/led-wall-virtual-production.md` | Virtual art department | Turn approved designs into camera-ready environments that hold their frame rate on the wall. Out: environments, levels of detail, performance record. | `blender.render`, `procgen.terrain`, `splat.train`, `blender.preview` | frame time within budget at wall resolution |
| `docs/pipelines/led-wall-virtual-production.md` | Plates | Film or render plates for 2D playback on the wall, such as driving scenes and windows. Out: plate spec or stitched plates. | `media.probe`, `video.stabilize`, `blender.render`, `media.verify` | plate spec met: size, bit depth, overlap, height |
| `docs/pipelines/led-wall-virtual-production.md` | Colour calibration | Correct the content-to-wall path so the camera records the colours the content means. Out: wall colour transform, calibration report. | `media.probe`, `measure.grade`, `color.ocio_lut` | patches within tolerance after correction |
| `docs/pipelines/led-wall-virtual-production.md` | Content ingest | Stage every item in shooting order, to the agreed codec and names, through the calibration. Out: content in shooting order, manifest. | `media.transcode`, `video.grade`, `media.verify`, `media.probe` | codec, naming, frame rate and performance checked per item |
| `docs/pipelines/led-wall-virtual-production.md` | Pre-light | Test lighting, content orientation and every setup before the shoot day. Out: simulated in-camera tests, decisions. | `blender.render`, `video.relight`, `measure.visual` | the cinematographer's look agreed in writing |
| `docs/pipelines/led-wall-virtual-production.md` | In-camera shoot | Shoot in front of the wall with tracking driving the inner frustum, logging every take. Out: takes, take log. | `blender.render`, `video.segment`, `video.matte_refine` | take log complete; tracking and sync recorded |
