# Stage 7, `shoot`: frame by frame

**For.** Make the motion: move the puppet a little, take one frame, and repeat, following the pose sheet, so the
shot's timing, holds and arcs come from the poses themselves.

**Takes.** From `animatic`: the shot's length, the pose clock and the planned hits. From `fabrication`: puppets,
mouths and the set.

**Makes.** Per shot, under `shots/<shot>/`:
- `sheet.json`: `{"fps": 24, "frames": ["P1", "P1", "P2", ...]}`, the pose shown on each frame (on twos each pose
  fills two frames).
- `frames/0001.png` and on, one photograph or render per frame.
- `plate.png`: the empty set from the same camera and light, shot before the camera moves.
- `masks/0001.png` and on: white on the puppet and any rig, one a frame (shot route: from `video.segment` prompted
  on the first frame; made route: the render's object pass).

**How.** Plan the poses first: key poses, then the breakdowns, then the spacing; anticipation before a move,
overshoot and settle after it, arcs, and squash that keeps volume. Made route: key the armature only on pose frames
with constant interpolation, so Blender holds each pose until the next (never a smooth curve), render the poses
once with `blender.render` and expose them by the sheet; mouths change on the pose frames only (`face.visemes`
then `motion.step` with `levels` 4 to snap to drawn shapes). Shot route: a fixed camera on a stand, manual exposure,
white balance and focus locked, the room dark but for the set's lamps; onion skin between the last frame and the
live view.

**Operations.** `blender.render` (made route; send the whole range as one call); `face.visemes`; `motion.step`;
`video.segment` for masks on photographed shots; `ffmpeg.run` to expose poses into frames.

**Settings that matter.** On a real set: every camera setting manual, white balance included; a shutter at least one
mains light cycle long, since LED lamps flicker; the animator in dark clothes, stepping out of shot the same way at
every capture. 12 poses a second by default, 24 for fast action, 8 for a rough look; strong poses held 3
to 6 frames; no motion blur on a render of a held pose; first and last pose of a loop differ by one step.

**Check that ends the round.** `stop_check.py measure shots/<shot>/frames --static static.png --sheet
shots/<shot>/sheet.json`: every repeated pose holds and every new pose moves; the static region's flicker is
measured (it passes here or goes to the deflicker in rig removal). Then the shot played once against the animatic.

**World holds after.** Frames, sheet, plate and masks for every shot.

**Usual failures.** Smooth interpolation instead of poses; a shot's length off the animatic; the plate shot after
the camera was touched; masks that miss a rig rod.

**Hosted.** Code route only: no generator holds stepped poses.

**Ask the index.** "How do I key a Blender armature so each pose holds?" "How many frames should a strong pose hold?"

**Sources.** `SOURCES.md`: practice on rates (12, 24, 8 poses a second), holds of 3 to 6 frames, arcs and settle;
the open capture tool's onion skin; one still per pose as the review sheet.
