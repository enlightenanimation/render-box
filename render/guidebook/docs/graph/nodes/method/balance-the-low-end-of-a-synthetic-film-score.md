# Balance the low end of a synthetic film score

Method · `method:balance-the-low-end-of-a-synthetic-film-score`

Synthesised and sampled scores turn bass-heavy; measure band energy after mixing, hold 20-120 Hz near -3 dB relative to the rest, drop pad notes below MIDI 48, and add 2nd and 3rd harmonics to bass.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/TECHNIQUE.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-opuscar)
- Also called: bass heavy mix, low end balance, small speaker bass

## When to use

An original score written as code (sampler events, numpy synthesis) for a film played on phones and laptops.

## Decide

Judge bass by measured band energy, not by ear on headphones.

## Inputs

Mixed score stem or full mix.

## Method

After mixing, measure energy per band; keep 20-120 Hz about -3 dB relative to the rest; remove sustained pad notes under MIDI 48; give bass lines harmonics so they speak on small speakers; compress voice first, then set it about 10 dB above music by RMS; master to about -14 LUFS with a true-peak limit.

## Expected artifact

A mix whose band report is balanced and loudness about -14 LUFS.

## Check

Band-energy report per section; loudness measurement on the final file.

## Failure clue

Muddy mix where dialogue disappears; bass inaudible on laptop speakers.

## Provenance

github.com/lemomo-ai/lemo-opuscar @439b98af (AGENTS.md, DIRECTOR.md, TECHNIQUE.md, styles/*/demo) TECHNIQUE.md sections 4-6

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): method:balance-the-low-end-of-a-synthetic-film-score provenance names 'lemomo ai lemo opuscar'
