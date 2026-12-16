# Transcribe a song to word-timed LRC

Method · `method:transcribe-a-song-to-word-timed-lrc`

Transcribe sung audio with a speech model that returns word timestamps and write LRC, SRT or JSON for lyric display and checking.

- Source: https://github.com/ace-music/ace-step-1.5/blob/ca1e85fe9430179831e6bc6be790c332190a3866/.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh
- First published 2025-09-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/ACE-Music/ACE-Step-1.5)
- Also called: LRC from audio, lyrics transcription

## When to use

Lyric timing is needed for a video or to check a generated song.

## Decide

Check the provider key exists without printing it before running.

## Inputs

Audio file, provider config.

## Method

Check key presence; send audio; collect word timestamps; group into lines; write LRC/SRT/JSON.

## Expected artifact

LRC file.

## Check

Compare transcribed words to intended lyrics.

## Failure clue

Hallucinated lines in instrumental parts.

## Provenance

ace-music/ace-step-1.5 .claude/skills/acestep-lyrics-transcription/SKILL.md

## Links

- alternative to [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): song-oriented output in LRC with word timing
- part of [ACE-Step 1.5](../repo/ace-music--ace-step-1.5.md) (`repo:ace-music/ace-step-1.5`): method:transcribe-a-song-to-word-timed-lrc provenance names 'ace music ace step 1 5'
