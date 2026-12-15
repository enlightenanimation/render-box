# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- **Trusting a low solve error.** Check that a test object sticks at the near, middle and far distance; a solve can report under a pixel and still slide where no points were tracked. Source: https://studio.blender.org/training/track-match-2/
- **Matching colour by eye.** Scale the element's black and white per channel to values measured in the plate, in linear light. Source: https://www.youtube.com/watch?v=PVSVVUChRP0
- **Compositing in display space.** Convert the plate to scene-linear, do all blending there, and apply one view transform at the end. Source: https://www.reddit.com/r/blender/comments/1i3ofcm/why_i_composite_my_blender_renders_in_nuke/
- **Piling on grain, glow and fringing.** Keep every lens value at or below what the plate shows; overdone finishing is the fault viewers name first. Source: https://www.reddit.com/r/blender/comments/1o4pm7s/i_made_a_allinone_compositing_node_group_that/
- **Elements that do not light the scene.** A flash or fire must brighten nearby surfaces for the same frames; add an interactive light pass. Source: https://www.youtube.com/watch?v=wPwjQDMUjqY
- **Forgetting that things pass in front.** Matte the foreground first and plan occlusion before rendering; a perfect element over the actor's arm fails. Source: https://www.reddit.com/r/vfx/comments/1s4e5jj/solo_short_film_vfx_breakdown_of_a_6minute_hybrid/
- **Depending on a node pack across Blender versions.** Build the compositor tree in the script; a popular free node group broke when the compositor changed at 5.0. Source: https://www.reddit.com/r/blender/comments/1o4pm7s/i_made_a_allinone_compositing_node_group_that/
- **Reaching for a well-known tracker or matting model.** Read the licence first: the best-known point tracker and several matting and inpainting models are non-commercial.
- **Using FFmpeg's `perspective` or `boxblur` in `ffmpeg.run`.** Both need a GPL build the service does not carry; warp in `sandbox.run` with OpenCV and blur with `gblur`.

## Common failures and their fixes

- **Sliding.** The solve is poor or the scale is off. Fix: more frames, a better first guess for the field of view, or a 2D track for a shot that never should have been solved.
- **Floating.** No contact shadow or reflection. Fix: add both from stand-in geometry.
- **Milky or crushed element.** Levels not matched. Fix: measure the plate's black and white per channel and set the element to them in linear light.
- **Crawling edges on people in front.** A hard segment mask. Fix: matting, a one-pixel choke and temporal smoothing of the matte.
- **Overdone finishing.** Too much grain, glow or fringing. Fix: cap every lens value at what is measured on the plate.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From LaplaceYoung/dsh-directorx/skills/vfx-compositing (Apache-2.0).**
- Key in this order: light denoise (strength about 0.3; more softens faces) → matte → spill correction about 0.6 **on the edge zone only** (global suppression desaturates the subject) → edge feather 3 to 5 px at 1080p, 6 to 8 px on hair → composite → colour integration (saturation, shadow warmth, midtone contrast) → export with alpha as ProRes 4444 for more work, ProRes 422 HQ or H.264 for delivery.
- Judge in motion, not on a still. Checklist: light direction, temperature and shadows match; no halo or hard edge; hair alpha complete; grain matched (a clean CG element is the tell); edges steady in motion; depth of field, distortion and chromatic aberration matched; one colour space end to end.
- Put the plate's light into any generated background's prompt ("key from upper left, warm, shadows to the right").
- Agent loop: **define the look** (the plate is the look), **judge and compare** (the checklist is the judge sheet; `measure.visual` against the plate's untouched region), **add complexity** (matte, then light, then grain and lens last).
- Does not transfer: on-set advice (clean plates, markers, HDRI) except as a request to the user for inputs.

**From rebuildup/design-skills/skills/compositing (MIT).**
- One order for any composite: inspect sources → settle matte and alpha → match space → match colour and light → integrate edges and texture → verify frames and playback.
- Before touching effects, record each source's alpha kind (straight or premultiplied), colour space, bit depth, size, compression and frame rate: `media.probe` gives these.
- Name the composite's intent first (integration, reveal or matte, depth cue, texture) and fix one mismatch at a time.
- Re-open the exported file and judge that, not the working preview: `media.verify` then `video.frames`.
- Agent loop: **look up** (probe), **judge** (the re-read export). Does not transfer: nothing tool-specific; it is method.

**From scenario-labs/skills after-effects-compositing (MIT).**
- Keying rules stated with measurements; the tool is After Effects but the order and the tests carry over to our matte ops.
- **Measure the matte before admiring it**: view alpha as grey; spill as a number; levels and grain **per channel** from both layers.
- Build the matte in pieces: a hard **core** matte (choked 3 to 5 px so it stays inside the edge) plus a soft **edge** matte; the soft one alone decides hair, veils and motion blur.
- Clean with black and white clip points, not gain (their measure: gain opened holes in 54% of the core).
- Fix spill on the colour, never by choking the alpha: split the alpha plate from the colour plate.
- Integration is three readings: levels per channel, grain per channel, and a light wrap you barely see.
- 4:2:0 plates need temporal matte smoothing (edge chatter). One hero fix on one frame, then tracked through.
- A script cannot paint a matte: roto and paint are model or human steps. Ours: `video.segment` (SAM 2.1) for the core, `image.inpaint` for one clean frame, `video.inpaint` for the removal through the shot.
- Agent loop: **judge** (alpha-as-grey `image.sheet`; per-channel mean and standard deviation on a flat patch of plate and insert in `sandbox.run`), **add complexity** (core, edge, spill, wrap, grain).
- Does not transfer: Keylight, Key Cleaner and the pack's `ae.py`.

**From sideshowroberto/vfx-agent-toolkit/plugins/vfx-core/skills/loop-gauntlet (MIT; headings and contract read, body not).**
- A build-until-it-matches loop needs five things fixed before it starts: a clean reference set, one named camera per reference view, a rubric (fixed criteria scored 1 to 5 per view with a pass score), an evidence rule (an iteration counts only when every render file exists and is newer than the change), and stop rules (target met for N rounds, or no gain).
- Extra rules: a criterion nothing can fail is not scored; a materials or render criterion needs a stated lighting target; a count in a brief is a hypothesis until measured on the reference.
- Ours: references and cameras are world-state inputs, the rubric is a file in the world, `measure.xray` and `measure.visual` give the evidence, `world_compare` ranks the rounds.
- Agent loop: the whole **judge, compare, iterate** stage. Does not transfer: its DCC bridges.
- Destruction on a plate reads as real when the break starts from the contact point, and the pieces keep the object's volume: glue the fracture so it breaks in clusters, never into equal cubes. The image's own bake check measures volume and fall; judge the clustering by eye on three frames. Source: H-Style RBD Nodes, its listing and README.
- A camera read from one photograph (GeoCalib) holds roll and pitch to under a degree, but its focal length drifts most on a level, wide view where perspective says little about the lens: give the known focal length whenever the lens is known, and undistort wide-angle plates first. Source: GeoCalib, Veicht et al., ECCV 2024 (https://github.com/cvg/GeoCalib).
