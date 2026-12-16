# Measure the supplied track before cutting picture to it

Method · `method:measure-the-supplied-track-before-cutting-picture-to-it`

When a song is given, analyse it first (BPM, beat times, drop, sections, lyric timing) and derive the edit and segment choice from those numbers.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/diamai-157697.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: beat analysis first, cut on downbeat, music video from song

## When to use

A code video must be cut to a supplied song or a segment of it.

## Decide

Choose the excerpt and every cut from measured beat and section times, not by ear or guessed tempo.

## Inputs

The audio file (and lyrics if any).

## Method

Run beat and onset analysis; record BPM, beat grid, first downbeat and drop; choose a segment that starts on a downbeat and fits the duration (pick another if the song ends too soon); lay scene changes on beats and big moves on the drop; keep the timing table separate so rhythm edits touch only it.

## Expected artifact

A beat table and a film whose cuts sit on it.

## Check

List cut frames and compare them to beat times converted to frames; every cut within one frame of a beat.

## Failure clue

Cuts drift because a nominal BPM was assumed; excerpt starts mid-bar.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (30 s motion video measuring track with numpy; full-song music video prompts)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:measure-the-supplied-track-before-cutting-picture-to-it provenance names 'yihui dev awesome opus5 5 videos'
