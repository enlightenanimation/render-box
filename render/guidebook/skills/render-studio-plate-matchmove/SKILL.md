---
name: render-studio-plate-matchmove
description: Take live-action plates into a VFX shot - turnover and ingest with one colour pipeline, camera and object matchmove, roto, paint and prep to clean plates - so CG and compositing sit on the footage. Load it first for any shot that adds to or removes from filmed footage (VFX shot work, screen or sign replacement, rig removal in stop motion, LED-wall fixes).
---

# Plates, matchmove and prep

**Pipeline stages `turnover`, `matchmove` and `roto-prep`** of `docs/pipelines/vfx-shot.md`; also the rig-removal
stage of `docs/pipelines/stop-motion.md`. Hands the solved camera to `render-studio-layout`, and mattes and clean plates
to compositing (`render-box-vfx-shot-on-footage`).

## 1. Turnover and ingest

What arrives: plates pulled from the camera originals, the edit reference, camera and lens reports, framing charts
per sensor mode and lens distortion charts. Studios ask for plates debayered to one scene-referred space (ACES, for
example) with the dailies colour as reference, any pre-grade carried as a `.cdl` or `.cc` sidecar and never baked in.

- Probe every plate: `media.probe` for resolution, frame rate, frame range and colour tags; write `plates.json`.
- Set the colour pipeline once: an OpenColorIO transform from the plate space to the working space
  (`color.ocio_lut`), and the same transform back for delivery.
- Name shots and versions by the show's convention from the start; every later file carries that name.

Check: frame ranges, resolution and colour space match the turnover sheet. Failure to catch here: a grade baked into
plates, or two colour spaces nobody tracked, and frames that stop matching because vendors cropped or scaled
differently from the framing chart.

## 2. Matchmove

Match the filmed camera with a virtual one so CG lines up with the plate.

- Undistort with the lens chart when one exists; otherwise solve the distortion with the camera.
- `video.camera_solve` for a moving camera; `video.planar_track` for a flat surface (a screen, a sign, a wall);
  `video.point_track` for single features and object tracks.
- Put test objects on the solve (a grid on the ground plane, cones at tracked points) and render them over the plate.

Check: the solve error under the pixel limit the shot needs (state it
in the shot card); test objects do not slide against the plate over the whole range.

## 3. Roto, paint and prep

Separate subjects from the background and remove rigs, wires, markers and dust.

- Mattes: `video.segment` for the first pass, `video.matte_refine` for hair and motion-blurred edges; animate shapes
  on the tracks from step 2 rather than frame by frame.
- Clean plates: `video.inpaint` with a tracked region for markers, rigs and signs; `image.inpaint` for a single
  frame patch held on the track.

Check: matte edges hold on a checkerboard and on a flat grey over the whole range; no patch visible when the clean
plate is played at speed and flipped (`measure.visual` against the original outside the patch: unchanged).

## What Render Box does and what the set does

Render Box does ingest, colour transforms, tracking, solving, mattes and paint from the files it is given. It cannot
fix missing data from the shoot: without lens charts the distortion is estimated; without tracking markers on a blank
wall a planar solve may fail and the shot needs a manual track or a reshoot. Ask the set for charts, markers and
clean plates before the shoot, not after.

## Hand-off

`plates.json`, the solved camera (`camera.json` and a Blender camera), mattes and clean plates go to layout,
lighting and compositing. Delivery returns ungraded shots in the turnover's format and colour space
(`render-studio-review` before, `render-studio-grade-deliver` for the files).
