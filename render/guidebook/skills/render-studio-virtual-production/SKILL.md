---
name: render-studio-virtual-production
description: Plan and prepare an LED-wall (in-camera VFX) shoot - scope, virtual art department, virtual scout, previs and techvis, wall content in real time or as 2D plates, colour calibration and wall tests, stage setup, pre-light, shoot and dailies - stating what Render Box makes and what the stage crew does. Load it for any brief that shoots actors in front of an LED volume or a projected background.
---

# Virtual production on an LED wall

**Pipeline:** `docs/pipelines/led-wall-virtual-production.md`. Render Box makes the files a volume plays and the
plans and tests that prove each shot will work; the shoot itself happens on a stage with its crew.

## Order of work

| # | Stage | Render Box makes | On the stage | Gate |
|---|---|---|---|---|
| 1 | Scope and kickoff | the sequence list and what goes on the wall versus built physically | supervisors agree who supplies content | every sequence has a route (real-time 3D or 2D plates) |
| 2 | Virtual art department | environments with levels of detail for near and far screen size: `blender.render`, `procgen.terrain`, `splat.train` for scanned places | production designer decides what is built physically | stakeholder notes in; performance profiled |
| 3 | Virtual scout and previs | previs in the virtual set: `previs.render` (`render-studio-previs`) | director and cinematographer scout in the engine | the director approves the previs |
| 4 | Techvis | camera positions, lenses and heights per setup against the stage plan and wall size; frustum coverage per shot: `previs.render`, `measure.layout` | techvis animatic goes to the media server operator | every shot fits on the stage and stays on the wall |
| 5 | Wall content | real-time scenes, or 2D plates for playback (driving scenes) rendered and encoded to the stage's codec: `blender.render`, `media.transcode` | engine operator loads content | plays at the stage frame rate with no dropped frames |
| 6 | Calibration and wall tests | calibration patches and test charts as image files; the content-to-wall colour transform as an OpenColorIO config or 3D LUT: `color.ocio_lut` | DIT and LED technician play the patches through the camera; genlock or PTP sync | round trip matches; no moiré at the planned focus |
| 7 | Pre-light | nothing new; fixes to content from the run-through | cinematographer approves the look, gaffer treats the wall as a light | director and cinematographer agree what may change on the day |
| 8 | Shoot | nothing; changes to content made on set are versioned | in-camera capture with tracked camera and lens | dailies |
| 9 | Dailies and fixes | the fix list; moiré and wall faults handed to `render-studio-plate-matchmove` and compositing | supervisor checks the day's footage after wrap | each fault fixed tomorrow or listed for post |

## Plates for 2D playback

When the background is filmed (a city passing a car window), plan the array before the shoot: synchronised cameras,
10-bit 4:2:2 or better, each at least 3840 by 2160, at least 25 degrees of overlap for stitching, and a stitched
height about a quarter above the wall's. Low resolution or lens distortion shows on the wall as moiré or faults.
Render Box stitches, grades and encodes plates (`ffmpeg.run`, `video.grade`, `media.transcode`); it cannot make up
resolution the array did not capture.

## Failures to plan against

- Frame rate tested only on the stage: profile content against the stage hardware in the content stage.
- The camera sees colours the eye does not: a wrong colour space, transfer function, player, processor setting or
  white point; find it with the calibration round trip, never by grading the wall by eye.
- Moiré between wall pixels and the sensor, visible only through the camera: test at the planned focus distances.
- A strong lamp on the wall makes a hotspot; banding comes from low bit depth anywhere in the signal chain.
- Decisions normally left to post not made before the shoot: on a volume they are made in prep.
- Skipping the pre-light spends shoot time and forces fixes in post.

## Hand-off

Camera originals with the effect in the image go to editorial; the fix list goes to post (`render-studio-review`,
`render-studio-plate-matchmove`).
