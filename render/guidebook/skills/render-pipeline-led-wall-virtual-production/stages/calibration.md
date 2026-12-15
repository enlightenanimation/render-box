# Stage 5, `calibration`: make the wall read true through the camera

**For.** A correction for the content-to-wall path so the production camera records the colours the content means.
The capture is a stage job; the analysis and the transform are software. **Takes** the wall settings and the camera
list. **Hands to** `ingest` (the transform every item passes through) and `prelight`.

**Make.**
- A patch plan for the stage: patches played with no colour transform, wall and camera warmed up first (flat grey on
  the panels for 20 to 40 minutes), centre square exposed at 18 per cent with 17 and 19 per cent beside it, aperture
  around T4 to T8, shutter and rate left as shot, RAW where possible, focus pulled toward the camera just enough to
  soften the square's edge, about 10 frames a patch, playback with no frame blending or looping.
- From the captured plate: the patch values read in a region of interest, a fitted correction, and its export as an
  OpenColorIO config or a 3D LUT; then a verification capture through the correction.

**Operations.** `media.probe` and `video.frames` to pull patch frames; `measure.grade` for patch values and scopes;
`sandbox.run` for the fit (the open calibration tool's method, or a matrix and curve fit written for the job);
`color.ocio_lut` to bake the transform as a `.cube` (`config`, `transform`, `size`).

**Settings.** One correction per camera body and wall; recalibrate when either changes, or the processor's settings
do.

**Check.** On the verification capture, every patch within the tolerance the supervisor writes into `look.md`
(no source read gives a number; never assume one), white point matched, and the 17/18/19 per cent
patches still separate. A failed analysis means a new capture, not a new fit.

**The world holds** the patch plan, the fit script, the transform and the report.

**Usual failures.** The camera sees colours the eye does not (wrong metadata, player, processor, wall calibration or
white point); moire between panel pixels and the sensor, visible only through the camera; under-warmed panels;
exposure set by changing shutter or rate.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I bake an OpenColorIO transform to a cube?" "How do I read a picture's grade numbers?"

**Sources.** Practice: Netflix OpenVPCal repository (Apache-2.0, 145 stars): capture order, warm-up, exposure,
focus, frames per patch, export, verify. Studio: Netflix on-set infrastructure and common challenges (round-trip
checks, camera-sees-what-eye-does-not causes, moire). See [../SOURCES.md](../SOURCES.md).
