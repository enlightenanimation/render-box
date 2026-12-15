# Trim music so a planned drop beat lands on the measured drop

Method · `method:trim-music-so-a-planned-drop-beat-lands-on-the-measured-drop`

Plan kinetic-type shots in beats, measure the track's tempo and drops, and trim the source so the planned drop beat falls on the real drop: offset = drop_s - beat*60/bpm.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-show-reel/references/kinetic-type.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: beat sheet, kinetic typography timing, music drop sync

## When to use

A hype teaser in kinetic typography cut to licensed music.

## Decide

A requested BPM is only a search hint; the visual turn goes on a measured drop, not a loud-looking waveform.

## Inputs

Approved phrases, rights-cleared track, planned drop beat.

## Method

Analyse the used passage for grid strength, downbeats and drops; compute the source trim before film zero; apply it, re-analyse, then compile cues from bar/beat anchors rather than rounded seconds; a negative offset needs an authored lead-in or another drop, never clamping.

## Expected artifact

Timeline whose bar and drop cues align with decoded audio.

## Check

Compare first and last accents against decoded picture and audio before locking.

## Failure clue

Silent clamping of a negative offset; independently rounded seconds drifting off the grid.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/omh-show-reel/references/kinetic-type.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:trim-music-so-a-planned-drop-beat-lands-on-the-measured-drop provenance names 'rlaope oh my hermes'
