# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- **Tracking the blank screen.** Take features from the bezel and corners; a blank or reflective screen has nothing stable to follow. Source: https://www.schoolofmotion.com/tutorials/screen-replacement-after-effects-how-to
- **An insert with pure black.** Lift the insert's black to the screen-off level in the plate; real screens are never black on camera. Source: https://www.premiumbeat.com/blog/screen-replacements-in-after-effects/
- **Throwing away the real reflection.** Keep the plate's reflection at 10 to 30 percent over the insert; glare is what sells glass. Source: https://www.reddit.com/r/AfterEffects/comments/1syze3l/tutorial_realistic_screen_reflections_in_ae_2026/
- **An insert sharper than the shot.** Blur it to the plate's focus and add the plate's grain; a razor-sharp screen is the usual tell. Source: https://blog.frame.io/2016/11/17/screen-replacement-after-effects/
- **Animating the interface without the finger.** List the finger-down frames first and write the page animation to them. Source: https://www.reddit.com/r/AfterEffects/comments/my8bc1/ui_animation_planar_tracking/
- **Treating a bending or curved surface as a plane.** Check the track's residuals; a curved or flexing surface needs point tracks and a mesh warp. Source: https://www.reddit.com/r/vfx/comments/1sq0uqn/how_would_you_go_about_this_complicated_planar/
- **Accepting a track without looking.** Warp the plate by the inverse track; the surface must sit still in that check clip, or the insert will swim. Source: https://dvresolve.com/tutorial/screen-replacement-vfx-planar-tracker-fusion/
- **Expecting alpha from `web.capture`.** It writes MP4 only; for a screen insert that fills the quad no alpha is needed, and for overlays capture a matte page too.

## Common failures and their fixes

- **Drift on a blank screen.** Nothing inside to track. Fix: track the bezel and corners; use two reference frames.
- **Bright fringe at rounded corners.** The matte is larger than the display. Fix: measure the radius, choke by a pixel.
- **Flat, stuck-on look.** No reflections and blacks at zero. Fix: lift blacks, add reflections that move against the surface.
- **Fingers cut off or ghosted.** No occluder matte, or a hard one. Fix: segment, soften, and restore the plate on top.
- **A curved or spinning object treated as a plane.** Fix: hand it to VFX shot on footage and track the object.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From Blender 5.3.0 source (files node_composite_corner_pin.cc, node_composite_plane_track_deform.cc, rna_tracking.cc; GPL source, names only).**
- The two compositor nodes a screen insert uses, with their real sockets on the image's Blender.
- `CompositorNodeCornerPin`: inputs `Image`, `Upper Left`, `Upper Right`, `Lower Left`, `Lower Right` (vectors, in normalised frame coordinates), menus `Interpolation`, `Extension X`, `Extension Y`; outputs `Image` and `Plane` (the matte of the pinned quad).
- `CompositorNodePlaneTrackDeform`: inputs `Image`, `Motion Blur`, `Samples`, `Shutter`; outputs `Image` and `Plane`; it reads a plane track of a movie clip (`MovieTrackingPlaneTrack`: `name`, `markers`, `image`, `image_opacity`, `use_auto_keying`).
- Without a Blender track: key the four Corner Pin vectors per frame from corners found elsewhere (the OpenCV route below, or `video.segment`'s mask corners). This needs no tracking operator, so it runs headless in `blender.render`.
- Composite: insert → Corner Pin → over the plate with the `Plane` output as the mask, then the occluder matte on top. The compositor tree is `scene.compositing_node_group`.
- Agent loop: **write source** (keyed corners), **render**, **judge** (the `Plane` matte against the screen's own mask: overlap ratio per frame).
- Not checked: whether tracking operators (`clip.track_markers`, `clip.create_plane_track`) run in background mode; the operator definitions are outside the fetched source subset.

**From docs.opencv.org tutorial_homography (tutorial text cited; OpenCV is Apache-2.0).**
- The script route in `sandbox.run`, for when the screen's corners are known per frame.
- `H, _ = cv.findHomography(src_corners, dst_corners)` with the insert's four corners as source and the tracked screen corners as destination; `cv.warpPerspective(insert, H, (plate_w, plate_h))`; warp a white image the same way to get the matte.
- Four exact points need no outlier rejection; when corners come from many tracked features on the screen, pass `cv.RANSAC` and keep the inlier mask.
- Smooth each corner's path over time before solving (a short window), and solve at the plate's full size: sub-pixel jitter is what reads as a floating screen.
- FFmpeg's `perspective` filter is in the worker's refused (GPL) list, so the warp cannot be an `ffmpeg.run` graph: it is OpenCV in `sandbox.run`, or Corner Pin in `blender.render`. `overlay` is allowed for the final lay-over.
- Agent loop: **write source**, **judge** (reprojection error of the four corners in pixels, per frame).
- Not checked: that OpenCV is importable in `sandbox.run`'s Python (its stated packages are numpy, Pillow, matplotlib); if not, a 3×3 homography from four points is a small NumPy solve and Pillow's `Image.transform(..., PERSPECTIVE, coeffs)` does the warp.

**From dima-rdnv/claude-skills cinema4d-motion-tracker (MIT; the reading and solve sections read).**
- Why a track or solve fails on a screen shot, stated as checks that carry over to `video.camera_solve` and any corner tracker.
- Count the tracks alive on each frame, and more to the point the tracks that **span the problem frames**: a solve stops where no track bridges.
- Leave out frames before the action starts (black or slate frames) from the solve range.
- **Lock the focal length for short segments**: a short interior range solved with unknown focal length drifts.
- Solve in segments and join when one long solve fails; check the result by reprojecting the 3D points and reading the pixel error (about 5 px was their measure of a good match on their plate).
- Agent loop: **judge** (tracks per frame, reprojection error) before any insert is rendered. Does not transfer: Cinema 4D ids and calls.
