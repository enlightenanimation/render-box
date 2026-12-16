# Translate and dub a video in subtitle, TTS and render stages

Method · `method:translate-and-dub-a-video-in-subtitle-tts-render-stages`

Localize a video as separate stage commands: subtitles (platform captions first, Whisper fallback, translation into bilingual and target SRTs), TTS dubbing from the target SRT, then landscape or portrait renders with burned subtitles, each writing files to one work folder.

- Source: https://github.com/krillinai/OpenCreator/blob/27776a28fe33deec428a5a87625039eced2ddd05/skills/krillinai-cli/SKILL.md
- First published 2024-12-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/krillinai/OpenCreator)
- Also called: ai dubbing, bilingual subtitle video, vertical subtitles, video translation

## When to use

A video in one language must be published with translated subtitles and optionally a dubbed voice, landscape or vertical.

## Decide

Run stages one by one (the pipeline command only plans); choose bilingual subtitles over original video or target subtitles over the dubbed video.

## Inputs

Source video or link; origin and target languages; TTS provider config; subtitle style.

## Method

Subtitle stage: fetch platform captions when present, else transcribe; translate into bilingual and target-only SRTs and short vertical variants. TTS stage: synthesize target lines from the target SRT and mux onto the video. Render: landscape burns bilingual or target subtitles; vertical reframes to 9:16 with title bands and short subtitle lines. Optionally make a cover image from a complete prompt. Read each stage JSON result before the next.

## Expected artifact

Translated SRTs, dubbed audio/video and rendered landscape/portrait MP4s.

## Check

Check each stage JSON status and that output files exist; watch subtitle timing against speech; vertical subtitles stay within the frame.

## Failure clue

Dubbing longer than the original lines drifting out of sync; subtitles overflowing vertical frames.

## Provenance

https://github.com/krillinai/OpenCreator/blob/27776a28fe33deec428a5a87625039eced2ddd05/skills/krillinai-cli/SKILL.md

## Links

- part of [OpenCreator](../repo/krillinai--opencreator.md) (`repo:krillinai/opencreator`): method:translate-and-dub-a-video-in-subtitle-tts-render-stages provenance names 'krillinai opencreator'
- requires [SubRip subtitles (.srt)](../format/srt.md) (`format:srt`): method:translate-and-dub-a-video-in-subtitle-tts-render-stages method names 'srt'
