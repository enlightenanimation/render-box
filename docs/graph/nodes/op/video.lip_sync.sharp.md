# video.lip_sync.sharp

Render Box operation · `op:video.lip_sync.sharp`

Makes a filmed face's mouth say a new line with the mouth drawn at 512 pixels, for close-ups where video.lip_sync (256 pixels, the light route) looks soft: LatentSync 1.6 (ByteDance; code Apache-2.0, weights OpenRAIL++, which allows...

- Source: ops.py (OPS['video.lip_sync.sharp'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: video.lip_sync.sharp, 高清口型同步

## Guidance

Makes a filmed face's mouth say a new line with the mouth drawn at 512 pixels, for close-ups where video.lip_sync (256 pixels, the light route) looks soft: LatentSync 1.6 (ByteDance; code Apache-2.0, weights OpenRAIL++, which allows commercial use and bans a list of uses) on a GPU machine. Use it only on a person's own face and voice, with the documented consent of the person shown and of the voice; read the render-box-identity skill first. Use the light route when the face is under about 500 pixels wide, or to try a line quickly. The 4.7 GiB of weights are not in the image: the first call on a fresh machine pulls them, and an engine that has not mirrored them refuses WEIGHTS_NOT_MIRRORED:latentsync-1.6. video is one shot where the speaker faces the camera (cut at shot changes first), audio the person's own line. The face is followed with MediaPipe, turned onto the model's square, drawn sixteen frames at a time in windows that share overlap frames (default 4) and are blended there, and only the drawn mouth is put back at the face's own size. Writes out/lip_sync.mp4 (the shot with the new mouth and the line as its sound, cut to the line's length; trim false keeps the rest of the shot), out/matte.mp4 (white is replaced; every other pixel is the source's before the encode) and out/report.json: frames drawn, join_flicker (how much more the mouth changes at the joins between windows than between them; about 1 is steady), how the mouth's opening follows the line's loudness before and after, and, given transcript (audio.transcribe's transcript.json for the line), closure: whether the lips closed at each p, b and m. steps (default 20), guidance (1.5) and seed (1247) are the model's own. Limits: the model learned at 25 frames a second; a turn over about 45 degrees or a hand over the mouth can smear; no speed is measured yet. At most max_frames frames (default 300). consent is the render.consent.v1 .json record: project, document (where the signed permission is kept), disclosure, face_rights (the person shown), voice_rights (the voice heard) and non_deceptive, each exactly true, and inputs, the sha256 of video and audio of this call. A call without it is refused before any machine; a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any model loads, and the report keeps the record's hash. This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for close-up lip sync with a 512 px mouth. Not for still faces: use video.portrait_speak.

## Choice

- Best for: close-up lip sync with a 512 px mouth
- Not for: still faces
- Instead: `video.portrait_speak`
- Costs: cpu on g4, l4, start 45.0 s, 20.0 s per input_second (estimate), 18 GiB VRAM
- Limits: the first call on a fresh machine pulls them, and an engine that has not mirrored them refuses WEIGHTS_NOT_MIRRORED; At most max_frames frames (default 300); A call without it is refused before any machine; wall 3600 s
- Model: LatentSync 1.6
- Evidence (best_for, row): ops.py OPS['video.lip_sync.sharp'] guidance
- Evidence (costs, estimate): design estimate, not measured on any machine: twenty denoising steps for each sixteen frames at 512 pixels; the first call on a fresh machine also pulls 4.7 GiB
- Evidence (limits, row): ops.py OPS['video.lip_sync.sharp'] params and guidance
- Evidence (instead, row): ops.py OPS['video.portrait_speak'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Hosted

Not for making a talking character from a still when a hosted generator is available: it repairs words on footage that already moves. Use instead: `skills/render-box-natural-talking-head/SKILL.md`.

## Links

- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.lip_sync.sharp: its guidance names MediaPipe

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Li et al. on LatentSync](https://arxiv.org/abs/2412.09262) · Reviewed 2026-12-14 · video.lip_sync.sharp runs the LatentSync 1.6 U-Net, trained at 512 pixels, sixteen frames a window with Whisper features of the line. Obtain documented consent from the person shown and the person heard.
  **Limit** · The paper's results are the publisher's own. This route replaces the publisher's face finder with MediaPipe and joins windows by a weighted mean; no real run has measured its look, memory or speed. The weights are OpenRAIL++, which bans a list of uses.
