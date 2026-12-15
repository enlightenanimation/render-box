# Finger and hand fix: what Render Box does today, and what is not available yet

Finding wrong hands, tracking real ones, and repairing a hand in a picture.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `video.pose_track` (CPU, MediaPipe Pose and Face) | `video` (required); `track` both, body, face; `model` full or lite; `fps` 1 to 60; `max_seconds` 1 to 300 (default 60); `smooth_hz` 0 to 15 (default 6); `travel` image or in_place; `hfov_deg` 20 to 120; `name` | "Fingers are not tracked"; one person |
| `video.mocap` (GPU, MoCapAnything V2) | `video` (required); `max_seconds` 0.3 to 10; `travel`; `hfov_deg` 10 to 150; `figure` with `options`; `name` | Finger joints are in its 53-joint skeleton but nothing checks them (its gates are body reprojection, foot slide and joint limits); one person, still camera, 10 s |
| `human.build`, `motion.retarget` | figure with finger bones | No hand pose library |
| `video.hand_check` (CPU, MediaPipe Hand Landmarker) | `subject` (required); `expect_hands`; `max_hands`; `every_s`; `max_stills` | Cannot count a sixth finger; a hand it does not find is `not_read` |
| `video.hand_repair` (GPU, weights pulled on demand) | `video` (required); `max_hands`; `max_frames`; `size`; `margin`; `feather`; `steady_frames`; `seed`. Repairs the failing frames of a whole shot, steadied over time; reports the hand check before and after, and flicker | Tested with a stand-in model only; a hand the landmarker never finds is not repaired; hands under 60 pixels: upscale first |
| `image.inpaint` (LaMa), `image.segment`, `video.segment` | remove and fill; masks | LaMa fills background, it cannot draw a hand |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **MediaPipe Hand Landmarker** (Apache-2.0 / Apache-2.0): 21 landmarks a hand, handedness, on CPU; finger curl for retarget; a count-and-range check (`measure.hands`). Proposed as: extend `video.pose_track` (`track: hands`), new `measure.hands`. Size: 0.01 GB. Spec `mediapipe-hand-landmarker`.
- **rtmlib RTMW whole-body** (Apache-2.0 / Apache-2.0): 133 keypoints (body, hands, face, feet) for several people in one pass. Proposed as: extend `video.pose_track` (`model: rtmw`, `people` up to N). Size: 0.35 GB. Spec `rtmlib`.
- **HandRefiner method, rebuilt without MANO** (MIT code; hand ControlNet Apache-2.0 (0.72 GB); base SD 1.5 inpaint weights OpenRAIL-M): now `video.hand_repair` in the table above, which repairs the whole shot and not one still. Size: about 2.8 GB with the base model. Spec `handrefiner`.
- **MHR (Momentum Human Rig)** (Apache-2.0 / Apache-2.0): An open parametric body with hands, a MANO-free mesh source for the row above. Proposed as: package in image. Size: 0.7 GB. Spec `mhr`.
- **Anny** (Apache-2.0 / CC0-derived): Open MakeHuman-derived parametric body. Proposed as: package in image. Size: small. Spec `anny`.
- **Hand Posing (Blender extension)** (GPL-3.0-or-later): Hand pose presets on a rig. Proposed as: Blender extension. Size: small. Spec `hand-posing-extension`.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### Tau-J/rtmlib/README.md (Apache-2.0)

- Whole-body pose without the heavy framework: 133 points including 21 a hand, on ONNX Runtime, in three modes (`performance`, `balanced`, `lightweight`); returns points and a score for each.
- Port as the hand detector of the judge: per frame, count hands, read the 21 points and their scores; low scores or impossible bone lengths flag a bad hand.
- Maps to: no row reads hands today. `video.pose_track` gives 33 body and 478 face points, no fingers; `image.detect` finds a hand by the label "a hand" (box only). A hand reading is a new parameter or row (proposed: `track: hands` on `video.pose_track`, MediaPipe Hand Landmarker, Apache-2.0).
- Loop: judge and compare.
- Does not transfer: nothing found.

### Bing-su/adetailer/README.md (AGPL-3.0: method studied, nothing copied)

- The control set of a detect-then-inpaint repair: detector confidence threshold, minimum and maximum mask area as a share of the image, keep only the k largest detections, then mask growth and inpaint strength.
- Port as parameters of our repair step, so one bad hand in a crowd does not trigger repainting every hand.
- Maps to: `image.detect` (`box_threshold`, `text_threshold`), `image.segment` (`max_objects` as the top-k), `image.inpaint` (`grow` as mask growth).
- Loop: write source.
- Does not transfer: the extension itself; inpaint strength has no parameter of ours.
