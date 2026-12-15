# Make a short video from a topic with script, stock clips, voice and subtitles

Method · `method:make-a-short-video-from-a-topic-with-script-stock-clips-voice-and-subtitles`

From a topic, a model writes the script and search terms, stock clips are fetched and cut to the voice-over length, speech is synthesised, subtitles are timed and burned, and music is mixed into a finished vertical or landscape video.

- Source: https://github.com/harry0703/MoneyPrinterTurbo/blob/eebdcbc7eaa3fe9b9a1c6df1d2f7cc9a3a381375/app/services/task.py
- First published 2024-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/harry0703/MoneyPrinterTurbo)
- Also called: faceless video, moneyprinterturbo, topic to video
- 'faceless video' also names, in rank order: `method:draft-a-cheap-still-check-it-then-animate-under-a-spend-cap`
- 'moneyprinterturbo' also names, in rank order: `repo:harry0703/moneyprinterturbo`

## When to use

A narrated stock-footage short is needed quickly from a topic.

## Decide

Script and terms from the model; clips matched to terms; duration set by the voice-over.

## Inputs

Topic or script, voice, aspect ratio, API keys.

## Method

Generate script and keywords; fetch clips; synthesise voice; time subtitles; assemble clips to voice length; mix music; export.

## Expected artifact

MP4 video with subtitles.

## Check

Video plays to the end with speech, subtitles and no blank gaps.

## Failure clue

Keyword-matched clips that do not fit the sentence.

## Provenance

https://github.com/harry0703/MoneyPrinterTurbo/blob/eebdcbc7eaa3fe9b9a1c6df1d2f7cc9a3a381375/docs/skill/SKILL.md

## Links

- part of [MoneyPrinterTurbo](../repo/harry0703--moneyprinterturbo.md) (`repo:harry0703/moneyprinterturbo`): method:make-a-short-video-from-a-topic-with-script-stock-clips-voice-and-subtitles provenance names 'harry0703 moneyprinterturbo'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:make-a-short-video-from-a-topic-with-script-stock-clips-voice-and-subtitles expected_artifact names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in harry0703/moneyprinterturbo at eebdcbc7eaa3: README-en.md names 'ffmpeg'
