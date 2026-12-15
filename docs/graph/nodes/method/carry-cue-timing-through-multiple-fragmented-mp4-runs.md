# Carry cue timing through multiple fragmented MP4 runs

Method · `method:carry-cue-timing-through-multiple-fragmented-mp4-runs`

A fragment without a new base may continue at the previous fragment's end.

- Source: docs/methods-animation-motion.md#carry-cue-timing-through-multiple-fragmented-mp4-runs
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#carry-cue-timing-through-multiple-fragmented-mp4-runs)

## Decide

Keep each fragment's base, sample durations and composition timing under the track timescale. Derive a missing continuation only when a preceding end is known.

## Expected artifact

The next run starts at 600 ticks before any composition offset. A segment without a provable predecessor is flagged as timing-unknown.

## Check

Build two test runs with timebase 1,000, base 400 and lengths 80 and 120 ticks, then a run without its own base.

## Provenance

[Pinned upstream reference](https://github.com/shaka-project/shaka-player/blob/0f69376343f2cb8367e667c608215d2e2c0541b0/lib/text/mp4_vtt_parser.js#L145) · [Upstream terms](https://github.com/shaka-project/shaka-player/blob/0f69376343f2cb8367e667c608215d2e2c0541b0/LICENSE) (Apache-2.0).
