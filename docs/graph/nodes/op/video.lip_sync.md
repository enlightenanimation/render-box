# video.lip_sync

Render Box operation · `op:video.lip_sync`

Makes a filmed face's mouth say a new line, with MuseTalk 1.5 (MIT) on MediaPipe's face landmarks, on a GPU machine (a G4, then an L4).

- Source: ops.py (OPS['video.lip_sync'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: lip sync, lipsync, mouth alignment, video.lip_sync, 口型同步
- 'lip sync' also names, in rank order: `skill:render-box-talking-presenter`
- 'lipsync' also names, in rank order: `skill:render-box-talking-presenter`

## Guidance

Makes a filmed face's mouth say a new line, with MuseTalk 1.5 (MIT) on MediaPipe's face landmarks, on a GPU machine (a G4, then an L4). Use it only with the documented consent of the person shown and of the voice; read the render-box-identity skill first. video is one shot where the speaker faces the camera (cut at shot changes first), audio the new line. The largest face is followed. Writes out/lip_sync.mp4 (the shot with the new mouth and the line as its sound, cut to the line's length; trim false keeps the rest of the shot, silent; a line up to half a second longer than the shot is cut to it, a longer one is refused), out/matte.mp4 (white is replaced; every other pixel is the source's before the encode) and out/report.json: frames with a face, how the mouth's opening follows the line's loudness and at what lag, before and after, and warnings, which says in words when the face was lifted as far as it goes or the mouth follows weakly. A dark face is lifted for the model and put back by the same factor. Limits: the mouth is drawn at 256 pixels, so a close-up over about 500 pixels wide looks soft; a turn over about 45 degrees, a hand over the mouth or a beard can smear; teeth look soft on a dark face. The measure depends on the line: a spoken one gave 0.62 on a lit face (-0.03 before) and 0.73 on a dark one, whose own mouth scored 0.79 three frames early, so there only the timing improved; a whispered one 0.26 and 0.32, where the lag means little, so watch such a take with its sound. At most max_frames frames (default 600). consent is the render.consent.v1 .json record: project, document (where the signed permission is kept), disclosure, face_rights (the person shown), voice_rights (the voice heard) and non_deceptive, each exactly true, and inputs, the sha256 of video and audio of this call. A call without it is refused before any machine; a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any model loads, and the report keeps the record's hash. This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a filmed face saying a new line, 256 px mouth. Not for close-ups needing a sharp mouth: use video.lip_sync.sharp.

## Choice

- Best for: a filmed face saying a new line, 256 px mouth
- Not for: close-ups needing a sharp mouth
- Instead: `video.lip_sync.sharp`
- Costs: cpu on g4, l4, start 45.0 s, 32.0 s per input_second (measured), 8 GiB VRAM
- Limits: a line up to half a second longer than the shot is cut to it, a longer one is refused), out/matte; At most max_frames frames (default 600); A call without it is refused before any machine; wall 3600 s
- Model: MuseTalk 1.5
- Evidence (best_for, row): ops.py OPS['video.lip_sync'] guidance
- Evidence (costs, farm): live 12-01 on 3XL's 16 vCPU (a t2d-standard-16): a 4 s shot of 720p took 129 s of work; on one L4 46 s of work, 66 s in all on a machine just made
- Evidence (limits, row): ops.py OPS['video.lip_sync'] params and guidance
- Evidence (instead, row): ops.py OPS['video.lip_sync.sharp'] guidance
- Empty for want of evidence: practitioner_link

## Hosted

Not for making a talking character from a still when a hosted generator is available: it repairs words on footage that already moves. Use instead: `skills/render-box-natural-talking-head/SKILL.md`.

## Links

- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.lip_sync: its guidance names MediaPipe

## Linked from

- [Sync lipsync-2-pro](../model/sync-lipsync-2-pro.md) (`model:sync-lipsync-2-pro`) alternative to this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuseTalk](https://arxiv.org/pdf/2410.10122) · Reviewed 2026-12-12 · video.lip_sync uses MuseTalk 1.5 and an approved replacement performance to animate the mouth region. Obtain documented consent from everyone whose face or voice is used or replaced.
  **Limit** · This hosted ML route requires a GPU worker. Check phonemes, seams and continuity. Published speed does not predict the complete runtime or establish reuse rights.
