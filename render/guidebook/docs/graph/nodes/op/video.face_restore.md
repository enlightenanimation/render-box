# video.face_restore

Render Box operation · `op:video.face_restore`

Sharpens a soft face through a whole clip, for a close-up after video.lip_sync's 256 px mouth, an upscale or a heavy encode, with RestoreFormer++ (Zhouxia Wang, Apache-2.0 code and weights by its repository's licence, 0.29 GB) on a GPU...

- Source: ops.py (OPS['video.face_restore'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: video.face_restore, 视频人脸修复

## Guidance

Sharpens a soft face through a whole clip, for a close-up after video.lip_sync's 256 px mouth, an upscale or a heavy encode, with RestoreFormer++ (Zhouxia Wang, Apache-2.0 code and weights by its repository's licence, 0.29 GB) on a GPU machine. It changes a person's face, so use it only with that person's documented consent: consent is the render.consent.v1 .json record (project, document, disclosure and face_rights exactly true, inputs naming video by its SHA-256); without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled. video is the clip (one shot, at most max_frames frames, default 300, never more than 900). The largest face is followed through the clip (YuNet, MIT), cut with margin (default 0.3), restored at 512 pixels, mixed with the source by strength (default 0.8; lower keeps more of the real face), steadied over steady_frames neighbouring frames (default 3; 1 turns it off) and feathered back; the sound is the source's. After a lip sync, give matte (video.lip_sync's or video.lip_sync.sharp's out/matte.mp4, the same size and length): the restore is then let in only where the mouth was drawn, grown by about grow_px / 2 and feathered over grow_px (default 1% of the longer side, at least 4), and every other pixel stays the source's; the report adds after_mouth: the mouth's flicker (its change from frame to frame, source against result, steady when the ratio is at most 1.25) and the mouth's sharpness over that of the ring of face round it (under 1 the drawn mouth is softer than the face, which is what the repair is for). Writes out/restored.mp4 and out/report.json: sharpness (the variance of the Laplacian inside the face, before and after), flicker (steady true or false) and the consent record's hash. A restorer invents detail: run video.face_match against the person's own picture afterwards and look at the clip in motion. The weights are not in the image: the set (0.29 GB, hashed from its publisher's release on 14 Dec 2026) is pulled at first use, and a service that has not mirrored it answers WEIGHTS_NOT_MIRRORED. One whole-clip run on an L4: a generated 185-frame 768x768 face clip in 68 s, cold and warm alike, the same output both times, flicker steady. This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for sharpening a soft face through a clip. Not for enlarging the whole clip: use video.upscale.

## Choice

- Best for: sharpening a soft face through a clip
- Not for: enlarging the whole clip
- Instead: `video.upscale`
- Costs: cpu on g4, l4, start 45.0 s, 6.0 s per input_second (estimate), 6 GiB VRAM
- Limits: without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled; video is the clip (one shot, at most max_frames frames, default 300, never more than 900); the mouth's flicker (its change from frame to frame, source against result, steady when the ratio is at most 1; wall 3600 s
- Model: RestoreFormer++
- Evidence (best_for, row): ops.py OPS['video.face_restore'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one pass of the restorer a frame; untimed until a machine holds the weights
- Evidence (limits, row): ops.py OPS['video.face_restore'] params and guidance
- Evidence (instead, row): ops.py OPS['video.upscale'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Hosted

Not a generator: it sharpens a face on moving footage and never makes a performance or a character. Use instead: `skills/render-box-character-sheet-from-references/SKILL.md`.

## Links

- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): ops.py row video.face_restore: its guidance names YuNet

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Wang et al., RestoreFormer++: towards real-world blind face restoration from undegraded key-value pairs](https://github.com/wzhouxiff/RestoreFormerPlusPlus) · Reviewed 2026-12-13 · video.face_restore runs this network on the followed face of every frame at 512 pixels and steadies its change over time; its repository's licence file is the Apache License 2.0.
  **Limit** · The paper's results are the publisher's own, on aligned 512 pixel faces; here the face is cut by a followed box, not aligned by landmarks, and no real run has measured the look or the speed. A restorer invents detail and can drift from the person.
