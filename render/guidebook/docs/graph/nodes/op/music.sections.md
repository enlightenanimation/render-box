# music.sections

Render Box operation · `op:music.sections`

Divides a song (any audio or video input) into sections with librosa's agglomerative segmentation (ISC) over chroma and MFCC, on CPU with no trained weights.

- Source: ops.py (OPS['music.sections'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: music.sections, song form, song structure, verse chorus, 歌曲结构
- 'song structure' also names, in rank order: `repo:mir-aidj/all-in-one`

## Guidance

Divides a song (any audio or video input) into sections with librosa's agglomerative segmentation (ISC) over chroma and MFCC, on CPU with no trained weights. Writes out/sections.json: sections (each start_s, end_s and a label letter) and form, the letters in order (ABAB): sections that share a letter sound alike, by their pooled harmony and timbre. beats names music.beats's out/beats.json: boundaries then fall on its bar lines and each section carries bar_start. sections asks for that many (default one for about every 25 s, 2 to 12); a boundary closer than min_section_s (default 8) to the one before is dropped. The letters say what repeats, not what a part is: nothing here names a verse or a chorus. The call fails when a song over 60 s gives no boundary. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for where a song's parts change and which parts repeat. Not for beat or bar times: use music.beats.

## Choice

- Best for: where a song's parts change and which parts repeat
- Not for: beat or bar times
- Instead: `music.beats`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per input_second (estimate)
- Limits: sections asks for that many (default one for about every 25 s, 2 to 12); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['music.sections'] guidance
- Evidence (costs, estimate): design estimate, not a live call: chroma and MFCC frames and one agglomerative clustering, plus about 10 s on a machine's first call while numba compiles
- Evidence (limits, row): ops.py OPS['music.sections'] params and guidance
- Evidence (instead, row): ops.py OPS['music.beats'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row music.sections: writes out/sections.json
- uses [librosa](../tool/librosa.md) (`tool:librosa`): ops.py row music.sections: its guidance names librosa

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [librosa agglomerative segmentation](https://librosa.org/doc/latest/generated/librosa.segment.agglomerative.html) · Reviewed 2026-12-13 · music.sections cuts a song where chroma and MFCC frames change, with librosa's time-constrained clustering, then letters sections by their pooled features.
  **Limit** · The section count is asked for or set from length, never found. Letters group sections that sound alike and name no verse or chorus.
