# video.lip_sync

Render Box operation · `op:video.lip_sync`

Makes a filmed face's mouth say a new line, with MuseTalk 1.5 (MIT) on MediaPipe's face landmarks, on a GPU machine (a G4, then an L4).

- Source: ops.py (OPS['video.lip_sync'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: lip sync, lipsync, mouth alignment, video.lip_sync, 口型同步

## Guidance

Makes a filmed face's mouth say a new line, with MuseTalk 1.5 (MIT) on MediaPipe's face landmarks, on a GPU machine (a G4, then an L4). Use it only with the documented consent of the person shown and of the voice; read the render-box-identity skill first. video is one shot where the speaker faces the camera (cut at shot changes first), audio the new line. The largest face is followed. Writes out/lip_sync.mp4 (the shot with the new mouth and the line as its sound, cut to the line's length; trim false keeps the rest of the shot, silent; a line up to half a second longer than the shot is cut to it, a longer one is refused), out/matte.mp4 (white is replaced; every other pixel is the source's before the encode) and out/report.json: frames with a face, how the mouth's opening follows the line's loudness and at what lag, before and after, and warnings, which says in words when the face was lifted as far as it goes or the mouth follows weakly. A dark face is lifted for the model and put back by the same factor. Limits: the mouth is drawn at 256 pixels, so a close-up over about 500 pixels wide looks soft; a turn over about 45 degrees, a hand over the mouth or a beard can smear; teeth look soft on a dark face. The measure depends on the line: a spoken one gave 0.62 on a lit face (-0.03 before) and 0.73 on a dark one, whose own mouth scored 0.79 three frames early, so there only the timing improved; a whispered one 0.26 and 0.32, where the lag means little, so watch such a take with its sound. At most max_frames frames (default 600). This image's default video is H.264 (x264) with AAC in MP4. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.lip_sync: its guidance names MediaPipe

## Linked from

- [Sync lipsync-2-pro](../model/sync-lipsync-2-pro.md) (`model:sync-lipsync-2-pro`) alternative to this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuseTalk](https://arxiv.org/pdf/2410.10122) · Reviewed 2026-12-12 · video.lip_sync uses MuseTalk 1.5 and an approved replacement performance to animate the mouth region. Obtain documented consent from everyone whose face or voice is used or replaced.
  **Limit** · This hosted ML route requires a GPU worker. Check phonemes, seams and continuity. Published speed does not predict the complete runtime or establish reuse rights.
