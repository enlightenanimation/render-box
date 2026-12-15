# Drive HyperFrames visuals from pre-extracted per-frame audio bands

Method · `method:drive-hyperframes-visuals-from-pre-extracted-per-frame-audio-bands`

Extract RMS and frequency-band amplitudes per video frame from the soundtrack once, embed them as JSON in the page, and animate properties from that table so audio-reactive motion stays deterministic under seeked capture.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/hyperframes/references/audio-reactive.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: audio reactive, audio visualizer, music reactive motion graphics
- 'audio reactive' also names, in rank order: `skill:render-box-audio-visualizer-and-lyric-video`
- 'audio visualizer' also names, in rank order: `skill:render-box-audio-visualizer-and-lyric-video`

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

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:drive-hyperframes-visuals-from-pre-extracted-per-frame-audio-bands provenance names 'nateherkai hyperframes student kit'
- uses [JSON](../format/json.md) (`format:json`): method:drive-hyperframes-visuals-from-pre-extracted-per-frame-audio-bands summary names 'json'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in nateherkai/hyperframes-student-kit at 10511e5af86f: .claude/skills/gsap/scripts/extract-audio-data.py names 'ffmpeg'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:drive-hyperframes-visuals-from-pre-extracted-per-frame-audio-bands provenance names 'hyperframes'
