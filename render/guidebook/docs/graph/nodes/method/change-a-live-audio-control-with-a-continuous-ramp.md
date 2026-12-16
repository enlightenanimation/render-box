# Change a live audio control with a continuous ramp

Method · `method:change-a-live-audio-control-with-a-continuous-ramp`

Change an audio control during a sustained sound without introducing an audible jump.

- Source: docs/methods-audio-video.md#change-a-live-audio-control-with-a-continuous-ramp
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-audio-video.md#change-a-live-audio-control-with-a-continuous-ramp)

## Decide

Use a short editable automation ramp when a continuous audio parameter changes during a sustained note. If a new cue interrupts a ramp, begin from the parameter value evaluated at that cue.

## Expected artifact

Read the envelope on both sides of each event and inspect the decoded waveform for a discontinuity at the control change. Confirm the authored onset, final gain and absence of a sustained level change outside the chosen ramp. Keep the parameters and untouched tone.

## Check

Use a steady low-volume waveform and schedule a gain change from `0.2` to `0.8` across a short interval. Arrange the first event away from a zero crossing. Compare the smooth path with a hard step and interrupt it partway with a return to `0.2`.

## Failure clue

Read the envelope on both sides of each event and inspect the decoded waveform for a discontinuity at the control change.

## Provenance

[Tonejs/Tone.js at pinned source](https://github.com/Tonejs/Tone.js/blob/b48d2990b92e8c1068ea912a43dd5fd3ac6f64c3/Tone/core/context/Param.ts) · [Terms](https://github.com/Tonejs/Tone.js/blob/b48d2990b92e8c1068ea912a43dd5fd3ac6f64c3/LICENSE.md) (MIT).

## Links

- uses [tone](../tool/tone.md) (`tool:tone`): docs/methods-audio-video.md#change-a-live-audio-control-with-a-continuous-ramp names Tone.js
