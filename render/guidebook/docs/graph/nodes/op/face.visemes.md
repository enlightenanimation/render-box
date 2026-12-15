# face.visemes

Render Box operation · `op:face.visemes`

Mouth shapes for 2D and stylized lip sync from a transcript's timed words, with no audio model.

- Source: ops.py (OPS['face.visemes'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: face.visemes, 口型序列

## Guidance

Mouth shapes for 2D and stylized lip sync from a transcript's timed words, with no audio model. transcript is audio.transcribe's out/transcript.json (words with start and end). Each word's spelling becomes a short run of the nine shapes lip-sync tools share (A closed for M B P, B teeth together, C open, D wide open, E rounded, F puckered, G teeth on lip for F V, H tongue up for L, X rest), spread over the word's time; a pause over 0.12 s rests the mouth; no shape is held under min_hold frames (default 2) at fps (default 30). shapes 6 folds G into B, H into C and X into A. Writes out/cues.json (start, end, shape), out/frames.json (the shape at each frame), out/face.json (render.face_curves.v1 with jawOpen and five mouth channels, so puppet.render and a Blender script key it like face.from_audio's file) and out/report.json (share of time per shape, most changes in a second). It reads spelling, not sound: cartoon accuracy for English, poor for other languages, and it cannot fix a wrong transcript. For a realistic face use face.from_audio. Fails VISEMES_NO_WORDS. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 2D, cartoon or puppet mouth shapes timed to the words. Not for animating a 3D face mesh: use face.from_audio.

## Choice

- Best for: 2D, cartoon or puppet mouth shapes timed to the words
- Not for: animating a 3D face mesh
- Instead: `face.from_audio`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['face.visemes'] guidance
- Evidence (costs, estimate): design estimate: a JSON file read and a few thousand words mapped in Python
- Evidence (limits, row): ops.py OPS['face.visemes'] params and guidance
- Evidence (instead, row): ops.py OPS['face.from_audio'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row face.visemes: writes out/cues.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row face.visemes: its guidance names Blender

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Rhubarb Lip Sync mouth shapes](https://github.com/DanielSWolf/rhubarb-lip-sync) · Reviewed 2026-12-13 · face.visemes names its nine mouth shapes (A to H and X) as lip-sync tools do, so a 2D rig drawn for those shapes can take its output. Only the naming is shared; no code or model is used.
  **Limit** · The shapes come from spelling and word times, not from sound. Words whose spelling and sound differ get approximate shapes, and timing inside a word is spread evenly.
