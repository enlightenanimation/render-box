# Bind sample table index travel to native sample count and duration

Method · `method:bind-sample-table-index-travel-to-native-sample-count-and-duration`

Use decoded sample positions to verify timing decisions.

- Source: docs/methods-audio-video.md#bind-sample-table-index-travel-to-native-sample-count-and-duration
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-audio-video.md#bind-sample-table-index-travel-to-native-sample-count-and-duration)

## Decide

Keep the source sample count and sample rate alongside the table mapping. Derive output-time traversal from physical duration, including the declared treatment of the last index.

## Expected artifact

The cue time and frequency agree within the output tolerance. A time shift caused by the source rate points to the index-to-time conversion.

## Check

Load two versions of a tone sampled at 44.1 and 48 kHz. Request the same real duration and decode both outputs for cue position and pitch.

## Failure clue

A time shift caused by the source rate points to the index-to-time conversion.

## Provenance

[Primary source](https://github.com/pure-data/pure-data/blob/bfa6db08d00a3eb73fb0ae37264391dc3dcad19c/doc/5.reference/tabread4~-help.pd#L211) · [Terms](https://github.com/pure-data/pure-data/blob/bfa6db08d00a3eb73fb0ae37264391dc3dcad19c/LICENSE.txt) (BSD-3-Clause).
