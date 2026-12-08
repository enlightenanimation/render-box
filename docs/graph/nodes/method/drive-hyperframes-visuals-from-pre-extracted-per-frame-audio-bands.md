# Drive HyperFrames visuals from pre-extracted per-frame audio bands

Method · `method:drive-hyperframes-visuals-from-pre-extracted-per-frame-audio-bands`

Extract RMS and frequency-band amplitudes per video frame from the soundtrack once, embed them as JSON in the page, and animate properties from that table so audio-reactive motion stays deterministic under seeked capture.

- Also called: audio reactive, audio visualizer, music reactive motion graphics

## When to use

Visuals must pulse or move with music or voice in a frame-by-frame captured HTML video.

## Decide

Pre-compute audio features at the render frame rate instead of using live Web Audio analysis, which is not reproducible when frames are seeked.

## Inputs

Audio or video file, target fps, number of bands.

## Method

Decode the audio, window it at 1/fps, compute RMS and log-spaced band energies normalised to 0-1, write a frames array to JSON, inline it in the composition, and in the timeline map frame index to band values (bass to scale, highs to glow) with smoothing done offline.

## Expected artifact

A JSON audio-data file and a composition whose motion follows it.

## Check

Render and compare peak frames with audio onsets; seek to random frames and confirm identical output across renders.

## Failure clue

Motion lags the beat by a constant offset (fps mismatch); jitter from unsmoothed bands.

## Provenance

nateherkai/hyperframes-student-kit .claude/skills/gsap/scripts/extract-audio-data.py; .claude/skills/hyperframes/references/audio-reactive.md

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
- uses [JSON](../format/json.md) (`format:json`)
