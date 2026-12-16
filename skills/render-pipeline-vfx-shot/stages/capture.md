# Stage 2, `capture`: camera mode and lens data

**For.** Know exactly what each camera mode records and how each lens bends, so every vendor crops, scales and
undistorts the same way. **Takes** `shots.json`. **Hands to** `turnover-<shot>` and `matchmove-<shot>`.

**Make.**
- `camera/<mode>.json` per sensor mode: captured size, active size, the framing lines and the scale to the delivery
  size, read from a filmed framing chart.
- `lens/<lens>.json` per lens: focal length, sensor width and a fitted distortion value from a filmed grid.
- When no chart was shot (footage arrives as is), write the facts `media.probe` gives and mark lens and framing
  `unknown`; matchmove then estimates the field of view and says so.

**Operations.** `media.probe` (size, rate, codec); `video.frames` to pull the chart frame; `image.perspective` to
read a horizon and focal length from straight lines in one chart frame; `sandbox.run` with OpenCV to fit the grid's
distortion. `video.camera_solve` reports a fitted `max_abs_k1` limit, so a lens file's value can be checked
against a solve later.

**Settings.** One file per sensor mode actually used, never one for the camera; one file per lens and focal length.

**Check.** The framing chart's lines, read back by script, fall where `camera/<mode>.json` says within 2 px; the
undistorted grid's lines are straight within 1 px over the frame.

**The world holds** the mode and lens files and the chart frames' hashes.

**Usual failures.** Vendors crop or scale differently and frames stop matching; a zoom treated as one lens; a lens
file written for a mode the shot did not use.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I read focal length and horizon from one picture?" "What does camera_solve refuse?"

**Sources.** Studio: Netflix VFX best practices (framing chart per sensor mode, distortion chart per lens, shared
with every vendor). Practice: none read yet for chart capture; marked as a gap in [../SOURCES.md](../SOURCES.md).
