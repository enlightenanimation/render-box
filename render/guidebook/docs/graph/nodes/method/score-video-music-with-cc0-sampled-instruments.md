# Write a soundtrack as a Python score played by CC0 instrument samples

Method · `method:score-video-music-with-cc0-sampled-instruments`

Notes, times and velocities are written in code, replaced by calibrated CC0 real-instrument samples, balanced, reverbed and limited to -15 LUFS, then checked by scripts; existing tracks are extended at beat-aligned seams.

- Source: https://github.com/win-hao/music-mv/blob/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/real-music/SKILL.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/wish-motion/skills)
- Also called: cc0 instrument score, code composed bgm, seamless music extension

## When to use

A video needs exact-timed acoustic music (or a longer version of a track) and the agent cannot listen.

## Decide

Only CC0 real-instrument samples, never synth tones posing as instruments; one moving line at a time in short promos; every edit saved as a new version.

## Inputs

Timeline of sections and hits, tempo, mood; CC0 sample library (VCSL, VSCO-2-CE, music box).

## Method

1) Plan sections with changing instrumentation. 2) Write the score with pattern helpers; keep accompaniment below the melody register. 3) Render WAV, MP3, note list and stems. 4) Run the checks; adjust targets and save the next version. 5) For extension, find beat-aligned loop points by dynamic programming and check each seam.

## Expected artifact

Versioned 24-bit WAV and MP3 with notes JSON and stems.

## Check

Melody hit rate, onset grid offset, per-section loudness, band energy, mono compatibility; for seams high-frequency click ratio, loudness step and waveform correlation.

## Failure clue

Two busy lines fighting, harsh high violin leads, clicks at extension seams.

## Provenance

https://github.com/win-hao/music-mv (real-music/SKILL.md, real-music/examples/*.py)

## Links

- alternative to [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`): render-box synthesises tones; this plays sampled real instruments from a code score
- part of [music-mv](../repo/win-hao--music-mv.md) (`repo:win-hao/music-mv`): method:score-video-music-with-cc0-sampled-instruments provenance names 'win hao music mv'
