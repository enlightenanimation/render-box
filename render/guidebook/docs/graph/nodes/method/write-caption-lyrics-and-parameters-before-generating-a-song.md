# Write caption, lyrics and parameters before generating a song

Method · `method:write-caption-lyrics-and-parameters-before-generating-a-song`

Plan a song as a style caption (genre, mood, instruments, timbre, era, vocal), structured lyrics with section tags, and explicit duration, BPM, key, metre and language, then call the music model.

- Source: https://github.com/ace-music/ace-step-1.5/blob/ca1e85fe9430179831e6bc6be790c332190a3866/.claude/skills/acestep-docs/getting-started/Tutorial.md
- First published 2025-09-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/ACE-Music/ACE-Step-1.5)
- Also called: ACE-Step prompt, music caption, songwriting prompt

## When to use

A vocal track is to be generated with a text-to-music model.

## Decide

Use caption plus full lyrics mode; random or simple mode only for quick exploration.

## Inputs

Brief, target length, language.

## Method

Write caption across style dimensions; write lyrics with [Verse]/[Chorus] tags sized to duration; pick BPM/key/metre fitting genre; generate several takes; keep the best.

## Expected artifact

Audio file plus the caption, lyrics and parameters used.

## Check

Listen for section order and intelligible words; transcribe and compare to lyrics.

## Failure clue

Lyrics too long for the duration; caption with conflicting genres.

## Provenance

ace-music/ace-step-1.5 .claude/skills/acestep-songwriting/SKILL.md; acestep/SKILL.md

## Links

- part of [ACE-Step 1.5](../repo/ace-music--ace-step-1.5.md) (`repo:ace-music/ace-step-1.5`): method:write-caption-lyrics-and-parameters-before-generating-a-song provenance names 'ace music ace step 1 5'
