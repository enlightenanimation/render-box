# Mux the measured mix instead of the placeholder track

Method · `method:mux-the-measured-mix-instead-of-the-placeholder-track`

A picture renderer can write a silent audio stream that an automatic mux selects ahead of the intended mix.

- Source: docs/methods-pipeline-packaging.md#mux-the-measured-mix-instead-of-the-placeholder-track
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#mux-the-measured-mix-instead-of-the-placeholder-track)

## Decide

Name the picture stream and the intended mix stream separately in the mux configuration. Keep their source edits and the delivered mix independent so changes to one can be measured without obscuring the other.

## Expected artifact

Check the selected stream's waveform onset and a preceding silent sample range. Compare the decoded picture frames and total picture duration across the deliveries. A stream count by itself cannot distinguish the two mixes.

## Check

Make a short picture with an existing silent track and an independent mix containing one offset tone. Mux both by explicit stream choice and with automatic selection. Reopen both deliveries at the same sample rate and decode the first audio track.

## Provenance

[Animation and audio delivery workflow](https://github.com/mromidev/claude-animated-shorts/blob/e3b817b6afc6cd413466d43f11ba31209e034bbf/SKILL.md) · [MIT notice](https://github.com/mromidev/claude-animated-shorts/blob/e3b817b6afc6cd413466d43f11ba31209e034bbf/LICENSE).
