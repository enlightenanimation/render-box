# Render a lyric music video from audio and LRC

Method · `method:render-a-lyric-music-video-from-audio-and-lrc`

Render a music video with Remotion from an audio file, LRC lyric timings and a title: composition length from audio duration, waveform visualisation and the current lyric line shown.

- Source: https://github.com/ace-music/ace-step-1.5/blob/ca1e85fe9430179831e6bc6be790c332190a3866/.claude/skills/acestep-simplemv/scripts/render-mv.sh
- First published 2025-09-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/ACE-Music/ACE-Step-1.5)
- Also called: lyric video, simple MV
- 'lyric video' also names, in rank order: `skill:render-box-audio-visualizer-and-lyric-video`, `style:kinetic-typography/lyric-typography-edit`

## When to use

A generated song needs a shareable video.

## Decide

Derive timing from the LRC, length from the audio, nothing hardcoded.

## Inputs

Audio, LRC or JSON lyrics, title, optional background image.

## Method

Probe audio duration; parse LRC into start/end lines; render waveform and active line per frame; write MP4.

## Expected artifact

MP4 with synced lyrics.

## Check

Spot-check frames at several LRC timestamps; video length equals audio length.

## Failure clue

Lines off by a fixed offset; last line never ends.

## Provenance

ace-music/ace-step-1.5 .claude/skills/acestep-simplemv/

## Links

- part of [ACE-Step 1.5](../repo/ace-music--ace-step-1.5.md) (`repo:ace-music/ace-step-1.5`): method:render-a-lyric-music-video-from-audio-and-lrc provenance names 'ace music ace step 1 5'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:render-a-lyric-music-video-from-audio-and-lrc method names 'mp4'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:render-a-lyric-music-video-from-audio-and-lrc summary names 'remotion'
