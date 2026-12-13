# mix.build

Render Box operation · `op:mix.build`

Mixes a .mix.json over the timeline's lanes: {profile, lanes: {dialogue, music, foley, ambience: {gain_db, clips: [{src, at_s, in_s, dur_s, gain_db, pan, fade_in_s, fade_out_s}]}}, duck, room, masking, duration_s, rate}. Each src is one...

- Source: ops.py (OPS['mix.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio mixing, mix stems, mix.build, mixdown, 混音

## Guidance

Mixes a .mix.json over the timeline's lanes: {profile, lanes: {dialogue, music, foley, ambience: {gain_db, clips: [{src, at_s, in_s, dur_s, gain_db, pan, fade_in_s, fade_out_s}]}}, duck, room, masking, duration_s, rate}. Each src is one of the call's audio inputs. profile: film (-27 LUFS +-2, -2 dBTP), broadcast (-23 +-1, -1), streaming (-16 +-1, -1), social (-14 +-1, -1), or {lufs, tolerance_lu, true_peak_dbtp}; loudness is the whole programme's, BS.1770-4. duck {lanes (default music and ambience), depth_db 9, attack_ms 30, release_ms 300, threshold_dbfs -45, hold_ms 150} lowers those lanes while dialogue speaks, through gaps up to hold_ms. room {ir: an IR audio input or {rt60_s, predelay_ms, seed} for a synthetic room, sends: {lane: dB}} adds a room stem. One master gain meets the profile, and a look-ahead peak limiter holds the ceiling; its gain applies to every stem. Writes out/stems/<lane>.wav (float, summing to the mix), out/mix.wav (bits 24, default, or 32), out/mix.json (the gains and per-band dialogue ratios) and out/metrics.json. Blockers: loudness in the profile's window, true peak, clipping, the stems nulling against the mix, dialogue_band_index (dialogue above the rest in the 250 Hz to 4 kHz octaves, importance-weighted, at least masking.min_index, default 0.7; misses located by time) and, given reference (an earlier mix.wav), the re-render nulling against it. Warning: the limiter taking more than 6 dB. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mix.build: writes out/mix.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row mix.build: writes out/mix.wav

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) · Reviewed 2026-12-12 · For mix.build, check integrated programme loudness and true peak with an independent BS.1770-5 meter. The worker describes its own measurements against BS.1770-4.
  **Limit** · The built-in report does not establish revision 5 compliance. Check dialogue clarity, ducking and channel layout separately.
- [EBU R 128](https://tech.ebu.ch/publications/r128) · Reviewed 2026-12-12 · For mix.build, the broadcast preset targets −23 LUFS with a −1 dBTP ceiling. Check the destination’s EBU R 128 requirements on the delivered mix.
  **Limit** · The preset allows ±1 LU. R 128 limits that allowance to cases where the target is impractical. Linear production and distribution can require different peak ceilings.
