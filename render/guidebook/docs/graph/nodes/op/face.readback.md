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

Reads a rendered face back, the cheap check that a 3D or drawn face moves with its line: MediaPipe's Face Landmarker (Apache-2.0), on CPU, one face. video is the render with the line's sound (or name the line as audio); at most max_frames frames (default 600). Writes out/readback.json (the mouth's opening, the sound's loudness and the landmarker's 52 ARKit-named blendshape scores, each frame) and out/report.json: lip_sync {lag_frames, correlation}, where a positive lag means the mouth opens after the sound and within 1 frame is the aim; and, given track (face-layers' out/face_track.json; track_offset is the track frame index of the video's first frame, default 0), r for each channel the track moves, against its read-back score. A measure, not a verdict: the landmarker's scores are its own estimate, so read r and the lag, not the values; a whisper measures low on any face. A clip with no face is not refused: its report says no_face and gives no lag. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): ops.py row face.readback: its guidance names Face Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row face.readback: its guidance names MediaPipe

## Linked from

- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MediaPipe Face Landmarker outputs for video](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker/python) · Reviewed 2026-12-12 · face.readback compares measured mouth opening with audio loudness. An authored track and track_offset also permit comparisons of sufficiently varying blendshape channels.
  **Limit** · A frame correlation is a timing diagnostic. It cannot identify a speaker or verify phonemes. When no face is seen, lag is unavailable.
