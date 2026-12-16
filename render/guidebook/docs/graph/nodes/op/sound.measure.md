# sound.measure

Render Box operation · `op:sound.measure`

Checks one render (any audio or video input; WAV read directly) and writes out/metrics.json, a studio.report.v1 envelope like the measure.* ops': checks with an id, blocker or warning, status, value, limit and where (time spans), a...

- Source: ops.py (OPS['sound.measure'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: beat analysis, check pitch, measure tempo, sound.measure, 声音节奏测量

## Guidance

Checks one render (any audio or video input; WAV read directly) and writes out/metrics.json, a studio.report.v1 envelope like the measure.* ops': checks with an id, blocker or warning, status, value, limit and where (time spans), a verdict that fails when any blocker fails, and a score from 0 to 1. Blockers: true_peak_dbtp, the 4x oversampled true peak at or below max_true_peak_dbtp (default -1); clipping_samples, none at or above 0.999 full scale; silent_throughout, something above silence_dbfs (default -60); cue_onsets_on_time, given cues (sound.cues's out/cues.json), a detected onset within tolerance_frames (default 1) at fps (default 24) of each cue with onset true (with music_cue, only the cues on that cue's track, since the render is that track alone), each miss located at its frame; determinism_null_dbfs, given reference (the same render made again), the largest sample difference at or below null_dbfs (default -120). Warnings: loudness_integrated_lufs, ITU-R BS.1770-4 gated, within tolerance_lu (default 1) of target_lufs; longest_gap_s at or below max_gap_s. A check with nothing to compare is not_applicable. readings holds sample peak, lead and tail silence, and the rest; onsets_s and cues list the onsets found and each cue's offset in frames. Music lanes, asked for by music_cue (a cue of the sheet, whose bpm and key it reads) or by any of their params: blockers tempo_bpm (the beat heard, autocorrelated from the onsets, within tempo_tolerance_pct, default 2, of bpm; half or double time passes with a reason) and key (Krumhansl-Kessler profiles over the chroma, one of the 24 keys written like "A minor"; the relative key passes with a reason); warnings onsets_on_beat_grid (the share of onsets within beat_tolerance_ms, default 35, of the 1/grid_division beat grid, default 4, from the cue's start, beat_offset_s or the best phase; at least min_on_grid, default 0.8, misses located), spectral_balance_db (each of six bands' share of the energy against the balance profile's range: music, bed for music under dialogue, dialogue or ambience; starting ranges, to be tuned by ear) and repetition_share (the share of the piece that copies an earlier stretch at least 4 s back, at most max_repetition, default 0.8 with a music cue). readings.music holds the estimates. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for pass/fail checks of a rendered sound. Not for window measurements: use audio.measure.

## Choice

- Best for: pass/fail checks of a rendered sound
- Not for: window measurements
- Instead: `audio.measure`
- Costs: cpu on cpu, start 45.0 s, 0.05 s per input_second (estimate)
- Limits: starting ranges, to be tuned by ear) and repetition_share (the share of the piece that copies an earlier stretch at least 4 s back, at most ; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['sound.measure'] guidance
- Evidence (costs, estimate): design estimate: a K-weighting filter, a 4x oversampled peak and one spectral-flux pass in numpy and scipy
- Evidence (limits, row): ops.py OPS['sound.measure'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.measure'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.measure: writes out/metrics.json

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ITU-R BS.1770-4 programme loudness and true peak](https://www.itu.int/rec/R-REC-BS.1770-4-201510-S/en) · Reviewed 2026-12-12 · sound.measure uses K-weighting, gated 400 ms blocks and an oversampled true-peak estimate. Compare its mono and stereo readings against reference signals and an independent meter for the stated revision.
  **Limit** · This is the revision cited by the worker. Its own interpolation filter, clipping limits, cue timing and verdict rules require separate checks. No meter certification is implied.
