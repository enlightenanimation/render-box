# Loudness meter vs ffmpeg ebur128 oracle

Verifier · `verifier:loudness-meter-vs-ffmpeg-ebur128-oracle`

Generated test signals are measured by the meter under test and by ffmpeg ebur128; momentary, short-term and integrated must agree within 0.1 LU, LRA 0.5 LU, true peak 0.2 dB.

- Source: https://github.com/storytold/filmcraft/blob/1ccb462c1277cb9cfbdc9bdfbdcc0df322258dcb/crates/audio-dsp/tests/loudness_oracle.rs
- Also called: EBU R128 oracle test

## Links

- part of [FilmCraft](../repo/storytold--filmcraft.md) (`repo:storytold/filmcraft`): read in storytold/filmcraft at 1ccb462c1277: crates/export/examples/bench_loudness.rs
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): verifier:loudness-meter-vs-ffmpeg-ebur128-oracle summary names 'ffmpeg'
