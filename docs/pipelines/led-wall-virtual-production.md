# Virtual production on an LED wall pipeline

In-camera VFX on an LED volume: scope, virtual art department, plates, visualisation and techvis, colour calibration, content ingest, pre-light, the shoot and dailies.

Ask for it by: LED volume shoot, in-camera VFX, virtual production stage, LED wall background. Lead skill: `skills/render-studio-virtual-production/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: led wall; led volume; led stage; virtual production; virtual set; in-camera vfx; icvfx; unreal stage; xr stage; produccion virtual; production virtuelle; 虚拟拍摄; led虚拟制片; バーチャルプロダクション; 버추얼 프로덕션; виртуальный продакшн; volume stage; led screen; led backdrop; in camera background; parallax background; video wall; video-wall; screen behind the actors; screen behind the presenter; wall behind the actors; stage wall; in camera; in-camera; led screen behind; tracked camera background.

Words and deliverables that point to it: led, volume, frustum, genlock, ndisplay, videowall, backdrop, stage.

When a brief could also be another kind, ask: Will it be shown live on an LED wall behind people being filmed?

Kind skill, every stage in full: `skills/render-pipeline-led-wall-virtual-production/SKILL.md`.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Scope (`scope`) | Decide which sequences go on the wall, by which route, and who supplies what. | `skills/render-pipeline-led-wall-virtual-production/stages/scope.md` | `media.evidence`, `video.frames` | code route | every sequence has a route and an owner | routes to the virtual art department |
| 2 | Virtual art department (`vad`) | Turn approved designs into camera-ready environments that hold their frame rate on the wall. | `skills/render-pipeline-led-wall-virtual-production/stages/vad.md` | `blender.render`, `procgen.terrain`, `splat.train`, `blender.preview` | image from references (environment concept) | frame time within budget at wall resolution | environments to visualisation |
| 3 | Plates (`plates`) | Film or render plates for 2D playback on the wall, such as driving scenes and windows. | `skills/render-pipeline-led-wall-virtual-production/stages/plates.md` | `media.probe`, `video.stabilize`, `blender.render`, `media.verify` | code route | plate spec met: size, bit depth, overlap, height | plates to ingest |
| 4 | Visualisation and techvis (`visualisation`) | Plan every setup in the virtual set and prove each camera move, position and lens fits the real stage. | `skills/render-pipeline-led-wall-virtual-production/stages/visualisation.md` | `board.from_previs`, `previs.render`, `blender.preview`, `splat.camera_path` | code route | every setup fits the stage and the wall | setups to calibration and the stage |
| 5 | Colour calibration (`calibration`) | Correct the content-to-wall path so the camera records the colours the content means. | `skills/render-pipeline-led-wall-virtual-production/stages/calibration.md` | `media.probe`, `measure.grade`, `color.ocio_lut` | code route | patches within tolerance after correction | transform to ingest |
| 6 | Content ingest (`ingest`) | Stage every item in shooting order, to the agreed codec and names, through the calibration. | `skills/render-pipeline-led-wall-virtual-production/stages/ingest.md` | `media.transcode`, `video.grade`, `media.verify`, `media.probe` | code route | codec, naming, frame rate and performance checked per item | staged content to pre-light |
| 7 | Pre-light (`prelight`) | Test lighting, content orientation and every setup before the shoot day. | `skills/render-pipeline-led-wall-virtual-production/stages/prelight.md` | `blender.render`, `video.relight`, `measure.visual` | code route | the cinematographer's look agreed in writing | approved setups to the shoot |
| 8 | In-camera shoot (`shoot`) | Shoot in front of the wall with tracking driving the inner frustum, logging every take. | `skills/render-pipeline-led-wall-virtual-production/stages/shoot.md` | `blender.render`, `video.segment`, `video.matte_refine` | code route | take log complete; tracking and sync recorded | takes to dailies |
| 9 | Dailies and fix list (`dailies`) | Check the day's takes for wall faults and decide whether the next setup or post fixes each. | `skills/render-pipeline-led-wall-virtual-production/stages/dailies.md` | `media.evidence`, `video.frames`, `measure.grade`, `video.grade_match` | code route | every take checked for moire, banding and hotspots | fix list to the next day or to post |

## Each round: what it needs, what it adds, and the world at its end

1. **Scope.** Needs from the stage before: the request. In: script, sequences, moods. Out: scope record: sequences, route per sequence, owners. Owner: virtual production supervisor. Check that ends it: every sequence has a route and an owner. World at end: scope record: sequences, route per sequence, owners, added to the world.
2. **Virtual art department.** Needs from the stage before: routes to the virtual art department. In: production design, references. Out: environments, levels of detail, performance record. Owner: virtual art department. Check that ends it: frame time within budget at wall resolution. World at end: environments, levels of detail, performance record, added to the world beside the outputs of stage 1.
3. **Plates.** Needs from the stage before: environments to visualisation. In: scope, environments. Out: plate spec or stitched plates. Owner: plate unit, VAD. Check that ends it: plate spec met: size, bit depth, overlap, height. World at end: plate spec or stitched plates, added to the world beside the outputs of stages 1 to 2.
4. **Visualisation and techvis.** Needs from the stage before: plates to ingest. In: environments, stage plan. Out: scout frames, techvis per setup, techvis animatic. Owner: previs and techvis artist. Check that ends it: every setup fits the stage and the wall. World at end: scout frames, techvis per setup, techvis animatic, added to the world beside the outputs of stages 1 to 3.
5. **Colour calibration.** Needs from the stage before: setups to calibration and the stage. In: wall, camera. Out: wall colour transform, calibration report. Owner: colour scientist, stage engineer. Check that ends it: patches within tolerance after correction. World at end: wall colour transform, calibration report, added to the world beside the outputs of stages 1 to 4.
6. **Content ingest.** Needs from the stage before: transform to ingest. In: content, calibration. Out: content in shooting order, manifest. Owner: media server operator. Check that ends it: codec, naming, frame rate and performance checked per item. World at end: content in shooting order, manifest, added to the world beside the outputs of stages 1 to 5.
7. **Pre-light.** Needs from the stage before: staged content to pre-light. In: staged content, setups. Out: simulated in-camera tests, decisions. Owner: cinematographer, gaffer. Check that ends it: the cinematographer's look agreed in writing. World at end: simulated in-camera tests, decisions, added to the world beside the outputs of stages 1 to 6.
8. **In-camera shoot.** Needs from the stage before: approved setups to the shoot. In: calibrated stage, content. Out: takes, take log. Owner: director, cinematographer, stage operator. Check that ends it: take log complete; tracking and sync recorded. World at end: takes, take log, added to the world beside the outputs of stages 1 to 7.
9. **Dailies and fix list.** Needs from the stage before: takes to dailies. In: the day's takes. Out: fix list. Owner: virtual production supervisor. Check that ends it: every take checked for moire, banding and hotspots. World at end: fix list, added to the world beside the outputs of stages 1 to 8.

## Studio practice, from published sources

- **Scope assessment and kickoff.** purpose: Set expectations: which sequences, what the wall can and cannot take, and who supplies content. handoff: Post, VFX and the virtual production supervisor agree who creates and delivers footage.
- **Virtual art department: build wall content.** purpose: Take designs from look development to real-time, camera-ready environments. gate: All stakeholder feedback is incorporated into the assets; performance is profiled off stage and on stage hardware. handoff: Content goes to the engine operator, and artists may change it in real time on set.
- **Plate capture (2D playback route).** purpose: Film background plates that can be replayed on the wall, for example for driving scenes. handoff: Editorial and post supervisor deliver plate selects for each scene to specification.
- **Virtual scout, previs and techvis.** purpose: Plan shots in the virtual set, then check camera moves, positions and lenses against the real stage. gate: Every shot is shown to fit on the stage and be achievable. handoff: The animatic goes to the media server operator and crew.
- **Wall and colour calibration.** purpose: Make wall content record correctly through the production camera. gate: Stage round-trip checks find mismatched colour space, transfer function, frame rate or missing genlock.
- **Content ingest and stage setup.** purpose: Stage the content in shooting order and lock the wall, players and cameras together. gate: Content is performance-optimised and quality-checked against the shooting schedule.
- **Pre-light run-through.** purpose: Stage and test everything: lighting, content orientation and each setup. gate: The director and director of photography agree what may change on the day.
- **In-camera shoot.** purpose: Capture the finished effect in camera with live tracked backgrounds.
- **Dailies and quality check.** purpose: Find artifacts before the next shoot day. handoff: Remaining fixes go to post.

Sources:

- Netflix Partner Help Center: virtual production context, plate capture, on-set infrastructure, common challenges (Netflix, None): https://studiopartner.netflix.net/studio/virtual-production-context
- The Virtual Production Field Guide, v1.2 (copy hosted by ROE Visual) (Epic Games, by Noah Kadner, 2019): https://www.roevisual.com/uploads/files/unrealengine-vpfieldguide-vp-field-guide-v1.2.02.pdf
- In-Camera VFX Best Practices (Epic Games, Unreal Engine documentation, None): https://dev.epicgames.com/documentation/en-us/unreal-engine/in-camera-vfx-best-practices-in-unreal-engine
- OpenVPCal README (Netflix (open source), None): https://raw.githubusercontent.com/Netflix-Skunkworks/OpenVPCal/main/README.md
