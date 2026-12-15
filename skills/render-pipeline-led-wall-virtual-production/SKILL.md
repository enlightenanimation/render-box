---
name: render-pipeline-led-wall-virtual-production
description: The full ordered pipeline for virtual production on an LED wall (in-camera VFX), from scope and the virtual art department through plate capture specs, virtual scout and techvis, wall-to-camera colour calibration, content ingest, pre-light, the shoot and dailies. Render Box makes the software parts - wall content, techvis, calibration analysis, a simulated through-the-camera test and the dailies check - and writes the specs for the parts done on a stage. Load it for any LED-volume, ICVFX or projected-background job; load render-pipeline-vfx-shot when the effect is added after the shoot.
---

# Virtual production on an LED wall: the pipeline

The effect is finished in camera: a tracked camera films actors in front of an LED wall showing a real-time or
played-back background. Nine stages, each a **round of work on one world** (`render-box-worlds`): write source,
run, measure, hand on only what passed. Read `render-box` and `render-box-worlds` first.

**What software does here, and what a stage does.** A physical stage, its panels, genlock, rigging and power cannot
be run by Render Box. The harness makes the content, the techvis, the calibration transform from captured patches,
a **simulated in-camera test** (the wall content rendered through the tracked camera's frustum, with a filmed or
rendered foreground) and the dailies check; for stage work it writes the specifications and checklists the crew
follows. Never report a stage-side step as done because its document exists.

**Owner rule: frames are film, not slides** (`render-studio-frames-are-film`): wall content is a place, never a
page; no text on the wall unless it is a lit prop in the scene.

**Styles.** Read the chosen style's file (`docs/styles/<style-slug>.md`) at the art department and pre-light
stages; photoreal styles demand the calibration stage in full, stylised walls still need it for skin tones.

## Stage order

| # | Stage id | Writes | Skill or file | Check that ends the round |
|---|---|---|---|---|
| 1 | `scope` | `scope.json` (sequences, route per sequence, who supplies what) | [stages/scope.md](stages/scope.md) | every sequence has a route and an owner |
| 2 | `vad` | environments, levels of detail, `perf.json` | [stages/vad.md](stages/vad.md) and `render-studio-look-dev` | frame time within budget at wall resolution |
| 3 | `plates` | `plates/spec.json` or stitched plates (2D playback route) | [stages/plates.md](stages/plates.md) | spec met: size, bit depth, overlap, height |
| 4 | `visualisation` | scout frames, `techvis/<setup>.json`, techvis animatic | [stages/visualisation.md](stages/visualisation.md) and `render-studio-previs` | every setup fits the stage and the wall |
| 5 | `calibration` | `calibration/wall.ocio` or `.cube`, report | [stages/calibration.md](stages/calibration.md) | patches within tolerance after correction |
| 6 | `ingest` | content in shooting order, `manifest.json` | [stages/ingest.md](stages/ingest.md) | codec, naming, rate and performance per item |
| 7 | `prelight` | `ict/<setup>/` simulated in-camera tests, decisions | [stages/prelight.md](stages/prelight.md) | the director of photography's look agreed in writing |
| 8 | `shoot` | takes (stage side), take log | [stages/shoot.md](stages/shoot.md) | take log complete; tracking and sync recorded |
| 9 | `dailies` | `dailies/<day>.json` fix list | [stages/dailies.md](stages/dailies.md) | every take checked for moire, banding, hotspots |

Stage 3 runs only for the 2D playback route (driving shots, windows); stage 2 only for the 3D route. Most jobs
have both.

## Stage skills

The index's stage skill for each stage id (the shared skill holds the method; the rows and stage files above hold
what this kind adds): `scope` → `render-studio-virtual-production`; `vad` → `render-studio-virtual-production`; `plates` → `render-studio-virtual-production`; `visualisation` → `render-studio-previs`; `calibration` → `render-studio-virtual-production`; `ingest` → `render-studio-virtual-production`; `prelight` → `render-studio-virtual-production`; `shoot` → `render-studio-virtual-production`; `dailies` → `render-studio-review`.

## How a round runs

1. **Read** the stage file, the style page and the previous stage's approved files only.
2. **Write targets first** in `look.md`: the check and its limit for this round.
3. **Make** with the operations the stage names; lowest rung first: one environment at preview quality before
   levels of detail, one setup before the day.
4. **Measure**; a fail names its cause and the next change, and the round reruns.
5. **Hand off** only the Writes files; a later stage sends notes back rather than editing earlier files.

## What travels through every stage

- **The wall specification**: panel size and pitch, panels across and up, curvature, processor input resolution and
  rate. Written at scope, read by every stage; a changed wall reruns visualisation, calibration and ingest.
- **The camera and lens list**: sensor size per mode and each lens's focal length, shared with the techvis and the
  tracked camera.
- **One content colour path**: content space, the calibration transform, the wall; the transform is applied once.
- **Shooting order**: ingest, pre-light and the shoot follow the schedule written at scope.

## Rerun rule

A changed environment reruns `vad` performance and `ingest`. A changed wall or camera reruns `visualisation` and
`calibration`. A dailies fault traced to content reruns the stage that made it; one traced to the stage is a note for
the crew, not a render.

## Stages a practitioner source does not yet cover

Repositories cover calibration, wall geometry, frustum projection and engine setup; no forum practice is folded in
yet, and stage safety, rigging and power are outside this skill (studio pages mention them in passing). Marked in
[SOURCES.md](SOURCES.md).

## Ask the index when unsure

- "How do I bake an OpenColorIO transform to a LUT for the wall?"
- "How do I render a background through a moving camera's view from a scene?"
- "How do I check a clip for moire or banding?"

## Hosted

Hosted: the maker line waits for the frontier-first decision. Meanwhile every stage runs on the open engine with
the operations named in its file.

Read [lessons.md](lessons.md) before the first round; add a line when a run teaches something this skill missed.
