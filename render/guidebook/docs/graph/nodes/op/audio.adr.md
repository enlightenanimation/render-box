# audio.adr

Render Box operation · `op:audio.adr`

Replaces one line inside a finished mix or a video's sound with a new take and matches it to the old line and to the lips.

- Source: ops.py (OPS['audio.adr'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.adr, automatic dialogue replacement, dialogue replacement, 对白替换

## Guidance

Replaces one line inside a finished mix or a video's sound with a new take and matches it to the old line and to the lips. mix is the audio or video; start_s and end_s the window the old line fills; line the new take. guide (optional) is the dialogue stem on the mix's clock, which the old line is measured on (else the mix's own window); bed (optional) the music and effects stem on the same clock, laid back under the new line (without it the window is silent but for the new line, faded over 20 ms at each edge). The new speech is stretched to the old line's length (FFmpeg's atempo, at most 0.8 to 1.25 times), put on the old line's onset and moved by the best match of the two loudness envelopes (within 0.5 s). On a video, Face Landmarker (face.readback) reads the mouth against the new sound, the line is moved once by the lag found, and the mouth is read again. Writes out/mix.wav (48 kHz mono), out/adr.mp4 on a video (the picture copied, out/adr.mkv where the image has no H.264), out/report.json and out/metrics.json. Blockers: onset, the new speech within 2 frames of the old at fps (default 24); lips, on a video with a face, the lag within a frame after the move. A warning: length, within a frame and not clamped. Read the words back with audio.line_check. For a drawn or 3D face, make its curves from the new take with face.from_audio instead. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for replacing one line inside a finished mix, matched to lips. Not for a new voice from text: use audio.speak.

## Choice

- Best for: replacing one line inside a finished mix, matched to lips
- Not for: a new voice from text
- Instead: `audio.speak`
- Costs: cpu on cpu, start 45.0 s, 0.8 s per input_second (estimate)
- Limits: The new speech is stretched to the old line's length (FFmpeg's atempo, at most 0; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.adr'] guidance
- Evidence (costs, estimate): design estimate: FFmpeg's atempo and NumPy on the window, and on a video Face Landmarker twice, about 15 ms a frame on CPU
- Evidence (limits, row): ops.py OPS['audio.adr'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.speak'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): ops.py row audio.adr: its guidance names Face Landmarker
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.adr: its guidance names ffmpeg

## Linked from

- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg atempo filter](https://ffmpeg.org/ffmpeg-filters.html#atempo) · Reviewed 2026-12-12 · audio.adr fits a replacement take by adjusting tempo with atempo. Compare the measured speech interval before and after fitting, including lines near the worker’s 0.8 and 1.25 limits.
  **Limit** · The clamp, onset alignment, bed replacement and lip checks belong to Render Box. A matching duration alone cannot establish synchrony.
