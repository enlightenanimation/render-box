# face.readback

Render Box operation · `op:face.readback`

Reads a rendered face back, the cheap check that a 3D or drawn face moves with its line: MediaPipe's Face Landmarker (Apache-2.0), on CPU, one face.

- Source: ops.py (OPS['face.readback'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: face motion check, face.readback, facial landmarks, 人脸关键点

## Guidance

Reads a rendered face back, the cheap check that a 3D or drawn face moves with its line: MediaPipe's Face Landmarker (Apache-2.0), on CPU, one face. video is the render with the line's sound (or name the line as audio); at most max_frames frames (default 600). Writes out/readback.json (the mouth's opening, the sound's loudness and the landmarker's 52 ARKit-named blendshape scores, each frame) and out/report.json: lip_sync {lag_frames, correlation}, where a positive lag means the mouth opens after the sound and within 1 frame is the aim; and, given track (face-layers' out/face_track.json; track_offset is the track frame index of the video's first frame, default 0), r for each channel the track moves, against its read-back score. A measure, not a verdict: the landmarker's scores are its own estimate, so read r and the lag, not the values; a whisper measures low on any face. A clip with no face is not refused: its report says no_face and gives no lag. Two measures do not lean on loudness. onset_offset_frames is the median frames from a sound's start to the mouth's nearest start of opening (positive: the mouth is late). transcript (audio.transcribe's transcript.json for the line) adds closure {events, hits, hit_rate, median_offset_frames}: at each p, b and m the words hold, found by English spelling, whether the lips closed within 2 frames. A hit rate under 0.7 on a spoken line means the mouth is not following the words, and a whisper still closes on p, b and m; the levels are first settings, not yet measured on filmed faces. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for checking a rendered face moves with its line. Not for identity of a face: use video.face_match.

## Choice

- Best for: checking a rendered face moves with its line
- Not for: identity of a face
- Instead: `video.face_match`
- Costs: cpu on cpu, start 45.0 s, 0.6 s per input_second (estimate)
- Limits: at most max_frames frames (default 600); A clip with no face is not refused; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Model: MediaPipe Face Landmarker
- Evidence (best_for, row): ops.py OPS['face.readback'] guidance
- Evidence (costs, estimate): design estimate: MediaPipe's Face Landmarker about 15 ms a frame on CPU, 24 frames a second of clip, plus the decode
- Evidence (limits, row): ops.py OPS['face.readback'] params and guidance
- Evidence (instead, row): ops.py OPS['video.face_match'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): ops.py row face.readback: its guidance names Face Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row face.readback: its guidance names MediaPipe

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MediaPipe Face Landmarker outputs for video](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker/python) · Reviewed 2026-12-12 · face.readback compares measured mouth opening with audio loudness. An authored track and track_offset also permit comparisons of sufficiently varying blendshape channels.
  **Limit** · A frame correlation is a timing diagnostic. It cannot identify a speaker or verify phonemes. When no face is seen, lag is unavailable.
