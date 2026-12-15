# VFX shot work pipeline

A VFX house's shot pipeline: breakdown and shot naming, camera and lens capture, plate turnover, previs, matchmove, roto and prep, assets and animation, lighting, compositing, review and delivery.

Ask for it by: VFX house pipeline, visual effects shots, add a CG creature to footage, sign replacement on plates, compositing pipeline. Lead skill: `skills/render-box-vfx-shot-on-footage/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: visual effects; vfx shot; add to footage; put into my footage; into our footage; on our footage; i filmed; we filmed; we shot; matched to the camera; match the camera; camera track; composite into; cg creature; set extension; sky replacement; screen replacement; efectos visuales; effets spéciaux; 特效镜头; 视效合成; 実写合成; vfx 합성; визуальные эффекты; clean plate; green screen; match move; rotoscoping; cg element; wire removal; digital double; add to my clip; add to my video; into my video; add a creature; make it look real; tracked to the shot; my clip; phone video; drone footage; surveillance clip; add to the footage.

Words and deliverables that point to it: vfx, footage, plate, plates, composite, compositing, tracked, roto, keying, greenscreen, matchmove, rotoscoping, composited.

When a brief could also be another kind, ask: Is there real footage the effect must be put into, matched to its camera?

Kind skill, every stage in full: `skills/render-pipeline-vfx-shot/SKILL.md`.

Project types that follow it: `screen-or-sign-replacement` (whole), `showreel-breakdown-and-tool-demo` (stages comp, review), `simulation-study` (stages assets-anim), `vfx-shot-on-footage` (whole).

Styles whose craft follows it: `footage-with-vfx`, `neon-night-and-light-trails`, `security-camera-footage`, `splat-and-scanned-reality`, `thermal-and-x-ray-imaging`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `vfx-shot-on-footage`: mixed. Best for removing, adding or relighting something in a filmed shot with a hosted video edit. Not for an exact match to a solved camera or a measured insert: use the code route (track, solve, composite).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Breakdown and shot naming (`breakdown`) | Decide which shots need an effect and how, and give each a name every later file carries. | `skills/render-pipeline-vfx-shot/stages/breakdown.md` | `media.probe`, `media.evidence`, `measure.cuts` | code route | every shot has one name, one method, one range | shot list to capture and turnover |
| 2 | Camera and lens capture (`capture`) | Record what each camera mode captures and how each lens distorts, so every vendor crops and scales alike. | `skills/render-pipeline-vfx-shot/stages/capture.md` | `media.probe`, `video.frames`, `image.perspective`, `video.camera_solve` | code route | framing chart read back; distortion fitted per lens | camera and lens records to turnover and matchmove |
| 3 | Plate turnover (`turnover`) | Give every later stage the same plate in one scene-referred space, with the editorial look kept beside it. | `skills/render-pipeline-vfx-shot/stages/turnover.md` | `media.probe`, `color.ocio_lut`, `video.grade`, `media.verify` | code route | round trip: the pulled plate matches the editorial proxy | plates to previs, matchmove and prep |
| 4 | Previs (`previs`) | Block cameras and timing for the effect before the build. | `skills/render-studio-previs/SKILL.md` | `previs.render`, `blender.preview` | code route | framing and timing approved | cameras and timing to matchmove and animation |
| 5 | Matchmove (`matchmove`) | Make a virtual camera that moves as the filmed one did, plus proxy geometry where things touch. | `skills/render-pipeline-vfx-shot/stages/matchmove.md` | `video.camera_solve`, `video.planar_track`, `video.point_track`, `image.geometry` | code route | solve within its limits and a three-distance stick test holds | camera to assets, animation and lighting |
| 6 | Roto and prep (`prep`) | Separate what stays in front and remove rigs, wires, markers and dust. | `skills/render-pipeline-vfx-shot/stages/prep.md` | `video.remove_background`, `video.inpaint`, `image.inpaint`, `video.point_track` | code route | matte edges and clean-plate flicker checked in motion (measure.visual) | mattes and clean plates to compositing |
| 7 | Assets and animation (`assets-anim`) | Build models, rigs, matte paintings and caches, and animate them against the solved camera. | `skills/render-studio-animation/SKILL.md` | `rig.auto`, `particles.cpu`, `cloth.sim`, `blender.preview` | 3D model from image | dailies approval against the solved camera | elements to lighting |
| 8 | Lighting and render (`lighting`) | Light CG elements to the plate's light and render passes. | `skills/render-studio-lighting/SKILL.md` | `blender.render`, `real2sim.fit_light` | code route | element levels within 2 per cent of the plate's | passes to compositing |
| 9 | Compositing (`comp`) | Integrate passes into the plate: edges, grain, defocus and colour, leaving the plate untouched outside the effect. | `skills/render-box-vfx-shot-on-footage/SKILL.md` | `ffmpeg.run`, `measure.grain`, `video.grade_match`, `video.corner_pin` | code route | unchanged outside the effect; grain matched (measure.grain) | composites to review |
| 10 | Dailies and client review (`review`) | Put work in progress and candidate finals in front of the approver, versioned and noted. | `skills/render-pipeline-vfx-shot/stages/review.md` | `media.transcode`, `media.concat`, `media.verify` | code route | each version's note complete and marked WIP or FINAL | finals to delivery |
| 11 | Delivery (`delivery`) | Return finished shots that cut in beside the untouched shots and take the same grade. | `skills/render-pipeline-vfx-shot/stages/delivery.md` | `video.alpha`, `media.transcode`, `measure.grain`, `media.verify` | code route | every final checked against the show's delivery list (media.verify) | finals to the conform |

## Each round: what it needs, what it adds, and the world at its end

1. **Breakdown and shot naming.** Needs from the stage before: the request. In: script or edit. Out: shot list: names, method, frame ranges. Owner: VFX supervisor, VFX producer. Check that ends it: every shot has one name, one method, one range. World at end: shot list: names, method, frame ranges, added to the world.
2. **Camera and lens capture.** Needs from the stage before: shot list to capture and turnover. In: camera modes, lenses, charts. Out: camera mode and lens records. Owner: VFX supervisor, camera department. Check that ends it: framing chart read back; distortion fitted per lens. World at end: camera mode and lens records, added to the world beside the outputs of stage 1.
3. **Plate turnover.** Needs from the stage before: camera and lens records to turnover and matchmove. In: plates, edit reference, camera records. Out: linear plates, colour record. Owner: VFX producer, data wrangler. Check that ends it: round trip: the pulled plate matches the editorial proxy. World at end: linear plates, colour record, added to the world beside the outputs of stages 1 to 2.
4. **Previs.** Needs from the stage before: plates to previs, matchmove and prep. In: plates, shot list. Out: previs cameras and clay frames. Owner: previs artist. Check that ends it: framing and timing approved. World at end: previs cameras and clay frames, added to the world beside the outputs of stages 1 to 3.
5. **Matchmove.** Needs from the stage before: cameras and timing to matchmove and animation. In: plates, lens records. Out: solved camera, proxy geometry. Owner: matchmove artist. Check that ends it: solve within its limits and a three-distance stick test holds. World at end: solved camera, proxy geometry, added to the world beside the outputs of stages 1 to 4.
6. **Roto and prep.** Needs from the stage before: camera to assets, animation and lighting. In: plates. Out: mattes, clean plates. Owner: roto and prep artist. Check that ends it: matte edges and clean-plate flicker checked in motion (measure.visual). World at end: mattes, clean plates, added to the world beside the outputs of stages 1 to 5.
7. **Assets and animation.** Needs from the stage before: mattes and clean plates to compositing. In: solved camera, designs. Out: models, rigs, caches, matte paintings. Owner: modeller, animator, FX artist. Check that ends it: dailies approval against the solved camera. World at end: models, rigs, caches, matte paintings, added to the world beside the outputs of stages 1 to 6.
8. **Lighting and render.** Needs from the stage before: elements to lighting. In: elements, light reference. Out: lit element renders and passes. Owner: lighter. Check that ends it: element levels within 2 per cent of the plate's. World at end: lit element renders and passes, added to the world beside the outputs of stages 1 to 7.
9. **Compositing.** Needs from the stage before: passes to compositing. In: plates, passes, mattes. Out: ungraded composite frames. Owner: compositor. Check that ends it: unchanged outside the effect; grain matched (measure.grain). World at end: ungraded composite frames, added to the world beside the outputs of stages 1 to 8.
10. **Dailies and client review.** Needs from the stage before: composites to review. In: composites. Out: review proxies, version notes. Owner: VFX supervisor, client. Check that ends it: each version's note complete and marked WIP or FINAL. World at end: review proxies, version notes, added to the world beside the outputs of stages 1 to 9.
11. **Delivery.** Needs from the stage before: finals to delivery. In: finals. Out: finals, proxies, textless and mattes. Owner: VFX producer. Check that ends it: every final checked against the show's delivery list (media.verify). World at end: finals, proxies, textless and mattes, added to the world beside the outputs of stages 1 to 10.

## Studio practice, from published sources

- **Script breakdown, bid and shot naming.** purpose: Decide which shots need effects, by what method and at what cost, and give each a name to track. handoff: Editorial usually sets shot names by a predefined convention, used for all tracking.
- **Previs.** purpose: Draw the proposed effects first and settle camera angles with the director and cinematographer.
- **Camera and lens data from the shoot.** purpose: Record what each camera mode and lens does so effects match pixel for pixel. handoff: Framing charts are shared with every vendor, showing each scale and crop.
- **Plate pull and turnover.** purpose: Give vendors consistent plates with the colour information to match the editorial proxy. gate: Early round-trip tests between vendors, editorial and finishing confirm the colour pipeline. handoff: Delivery format (DPX or EXR and compression) is specified to vendors.
- **Matchmove (camera and object tracking).** purpose: Match the movement of the filmed action with a virtual camera. handoff: Other departments use the camera to place 3D elements into the plate.
- **Roto, paint and prep.** purpose: Separate subjects from the background and remove rigs, wires, markers and dust.
- **Assets, animation and effects.** purpose: Build models, rigs and textures, animate them and simulate fire, cloth, hair and other elements.
- **Lighting.** purpose: Light the virtual elements to match what the live-action camera captured.
- **Compositing.** purpose: Layer live action, computer graphics, matte paint, lighting and animation into one believable image.
- **Studio review of versions.** purpose: Put work-in-progress and candidate finals in front of the studio.
- **Final delivery to finishing.** purpose: Return finished shots that match the non-effects shots in grading. gate: VFX producer, VFX supervisor or post supervisor checks finals against the show's post specifications.

Sources:

- Netflix Partner Help Center: VFX best practices, review delivery, slates, shot naming (Netflix, None): https://studiopartner.netflix.net/studio/branded-vfx-best-practices
- Visual Effects Roles (City of Toronto, film industry office, None): https://www.toronto.ca/business-economy/industry-sector-support/film/careers-in-the-toronto-film-industry/visual-effects-roles/
- Nuke documentation: RotoPaint and Inpaint element removal (Foundry, None): https://learn.foundry.com/nuke/content/reference_guide/draw_nodes/rotopaint.html
