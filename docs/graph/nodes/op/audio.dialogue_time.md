# audio.dialogue_time

Render Box operation · `op:audio.dialogue_time`

Places a scene's lines on one clock by their turn timing and reads it back.

- Source: ops.py (OPS['audio.dialogue_time'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.dialogue_time, dialogue timing, time a line, 对白时长

## Guidance

Places a scene's lines on one clock by their turn timing and reads it back. turns is a .json input, studio.turns.v1: {fps (default 24), turns: [{take, speaker, gap_s or at_s, interrupt, id}]}, 2 to 32 turns in order, each take one of the call's inputs. gap_s is the time from the previous turn's speech end to this turn's speech start (default 0; negative overlaps); at_s puts this turn's speech start on the scene's clock; interrupt true cuts the previous speaker 0.15 s after this one starts, with a 30 ms fade. Speech in each take is found with Silero VAD (MIT), so silence at a take's head or tail does not shift it. Writes out/scene.wav (48 kHz mono, the turns summed, lowered only if it would clip), out/timing.json (studio.timing.v1: each turn's start, speech on and off in seconds and frames, and the overlaps) and out/metrics.json. Blockers: gaps, every turn's speech heard within a frame of where it was planned; interrupts, each cut speaker silent within a frame of the cut. A warning: gap_band, the scene's median gap between -0.1 and 0.5 s (people answer in about 0.2 s). It measures speech activity; it predicts no turn-taking (VAP is not in the image). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for putting a scene's lines on one clock by turn timing. Not for a single take's words: use audio.align.

## Choice

- Best for: putting a scene's lines on one clock by turn timing
- Not for: a single take's words
- Instead: `audio.align`
- Costs: cpu on cpu, start 45.0 s, 0.3 s per input_second (estimate)
- Limits: [{take, speaker, gap_s or at_s, interrupt, id}]}, 2 to 32 turns in order, each take one of the call's inputs; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Model: Silero VAD
- Evidence (best_for, row): ops.py OPS['audio.dialogue_time'] guidance
- Evidence (costs, estimate): design estimate: Silero VAD (about 1 ms a 32 ms window on one core) twice over each take, and NumPy
- Evidence (limits, row): ops.py OPS['audio.dialogue_time'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.align'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.dialogue_time: writes out/timing.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.dialogue_time: writes out/scene.wav

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Silero VAD speech timestamps](https://github.com/snakers4/silero-vad) · Reviewed 2026-12-12 · audio.dialogue_time uses Silero’s get_speech_timestamps on 16 kHz speech to locate the edges of each turn. Compare gaps and overlaps with independently annotated starts and ends.
  **Limit** · The interruption tail, fade and placement rules are local. Reusing the same detector for readback can repeat a boundary error.
