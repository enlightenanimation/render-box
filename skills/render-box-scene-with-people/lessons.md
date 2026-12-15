# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Using a still photo as the donor for a close-up face replacement: it cannot move its mouth or eyes and reads as a mask. Use a donor clip or frame wider.
- Running a people operation across a cut: tracks and identities do not survive it. Cut at shot changes first and send only the shot you change.
- Reaching for a popular face swapper: every one read (inswapper-based tools, SimSwap, FaceFusion, GHOST) ships non-commercial weights or a restricted licence. Stay with the donor plate. Source: https://github.com/deepinsight/insightface
- Trusting captured motion on a stylized figure: big heads and short legs slide and self-intersect. Scale root travel by leg length and lock the feet.
- Expecting fingers from body capture: `video.pose_track` says fingers are not tracked, and `video.mocap` checks only body and feet. Pose fingers from a small set.
- Solving cloth before the body motion is approved: any motion change voids the cache. Order it after retarget.
- Reading a face score as proof of identity: the operation itself says it is a casting and continuity measure only. Keep consent records as the proof.

## Common failures and their fixes

- A character's face drifts between shots. Fix: one figure file; for filmed faces gate on `video.face_match`.
- Feet slide. Fix: read the retarget report; shorten the clip or keep the clip in place and key the root.
- Mouth late or early. Fix: read `face.readback` lag; shift the take, do not stretch it.
- A still donor plate reads as a mask in close-up. Fix: use a donor clip, or widen the shot.
- Hands wrong in the hero frame. Fix: change the pose so the hand is whole or out of frame; no repair operation exists today.
- Content Credentials bind to the exact bytes: sign after the last transcode or crop, keep the signed master, and re-read the handed-off copy, because a platform re-encode breaks or strips them. Source: C2PA specification and the c2pa-python README (https://github.com/contentauth/c2pa-python).
- Mark last: measured on a 1280x720 picture with the publisher's ONNX models, the mark costs about 48 dB PSNR and reads back after a JPEG at quality 75 and at half size; any edit after marking can break it, so mark the final pixels once.
