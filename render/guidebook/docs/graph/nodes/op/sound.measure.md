# sound.measure

Render Box operation · `op:sound.measure`

Checks one render (any audio or video input; WAV read directly) and writes out/metrics.json, a studio.report.v1 envelope like the measure.* ops': checks with an id, blocker or warning, status, value, limit and where (time spans), a...

- Source: ops.py (OPS['sound.measure'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: beat analysis, check pitch, measure tempo, sound.measure, 节拍检测

## Guidance

Checks one render (any audio or video input; WAV read directly) and writes out/metrics.json, a studio.report.v1 envelope like the measure.* ops': checks with an id, blocker or warning, status, value, limit and where (time spans), a verdict that fails when any blocker fails, and a score from 0 to 1. Blockers: true_peak_dbtp, the 4x oversampled true peak at or below max_true_peak_dbtp (default -1); clipping_samples, none at or above 0.999 full scale; silent_throughout, something above silence_dbfs (default -60); cue_onsets_on_time, given cues (sound.cues's out/cues.json), a detected onset within tolerance_frames (default 1) at fps (default 24) of each cue with onset true (with music_cue, only the cues on that cue's track, since the render is that track alone), each miss located at its frame; determinism_null_dbfs, given reference (the same render made again), the largest sample difference at or below null_dbfs (default -120). Warnings: loudness_integrated_lufs, ITU-R BS.1770-4 gated, within tolerance_lu (default 1) of target_lufs; longest_gap_s at or below max_gap_s. A check with nothing to compare is not_applicable. readings holds sample peak, lead and tail silence, and the rest; onsets_s and cues list the onsets found and each cue's offset in frames. Music lanes, asked for by music_cue (a cue of the sheet, whose bpm and key it reads) or by any of their params: blockers tempo_bpm (the beat heard, autocorrelated from the onsets, within tempo_tolerance_pct, default 2, of bpm; half or double time passes with a reason) and key (Krumhansl-Kessler profiles over the chroma, one of the 24 keys written like "A minor"; the relative key passes with a reason); warnings onsets_on_beat_grid (the share of onsets within beat_tolerance_ms, default 35, of the 1/grid_division beat grid, default 4, from the cue's start, beat_offset_s or the best phase; at least min_on_grid, default 0.8, misses located), spectral_balance_db (each of six bands' share of the energy against the balance profile's range: music, bed for music under dialogue, dialogue or ambience; starting ranges, to be tuned by ear) and repetition_share (the share of the piece that copies an earlier stretch at least 4 s back, at most max_repetition, default 0.8 with a music cue). readings.music holds the estimates. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.measure: writes out/metrics.json

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ITU-R BS.1770-4 programme loudness and true peak](https://www.itu.int/rec/R-REC-BS.1770-4-201510-S/en) · Reviewed 2026-12-12 · sound.measure uses K-weighting, gated 400 ms blocks and an oversampled true-peak estimate. Compare its mono and stereo readings against reference signals and an independent meter for the stated revision.
  **Limit** · This is the revision cited by the worker. Its own interpolation filter, clipping limits, cue timing and verdict rules require separate checks. No meter certification is implied.
