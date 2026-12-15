# Worked source: a per-lane mix with what the image admits today

Written, not run. Two calls:

1. `ffmpeg.run` with the arguments in `voice_chain.args.json`: one voice file through high-pass, de-click, gate, two EQ bands, compressor and limiter. Every filter is on `ffmpeg.run`'s allowlist (read in `worker/ops_gpu.py`). Do the same for any lane that needs shaping, one call with items.
2. `mix.build` with `{"mix": "show.mix.json"}` and the four audio files as inputs. The field names follow the operation's guidance in `render_ops`: lanes `dialogue`, `music`, `foley`, `ambience`; clip fields `src, at_s, in_s, dur_s, gain_db, pan, fade_in_s, fade_out_s`; `duck`, `room`, `masking`, `profile`.

The three checks, all from `mix.build`'s own `out/metrics.json`:
1. Integrated loudness inside the `social` window (-14 LUFS, plus or minus 1), true peak at or under -1 dBTP.
2. `dialogue_band_index` at least 0.7 (the voice stays above the bed from 250 Hz to 4 kHz).
3. Stems null against the mix; the limiter takes less than 6 dB.

Unverified: whether an empty `clips` list is accepted for a lane (drop the lane if not), the exact nesting of `room.ir` for a synthetic room, and the two output options in the voice chain.
