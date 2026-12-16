# Write one script with display and spoken token layers

Method · `method:write-one-script-with-display-and-spoken-token-layers`

Keep a single token script where each token has a display form for captions and an optional spoken form for TTS, grow a pronunciation lexicon, and map TTS word times back onto display tokens.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/.claude/skills/changelog-video/references/script-voice.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: TTS phonetics, caption alignment, pronunciation lexicon, two-layer script

## When to use

Voiceover plus captions where acronyms, slash commands or code terms must be read aloud differently from how they are shown.

## Decide

Tokens identical in both layers stay bare strings; diverging ones become display/spoken pairs from the lexicon; unknown terms are asked, added and listened to, never guessed.

## Inputs

Script lines, lexicon file, TTS word timestamps.

## Method

Write lines of tokens (one caption phrase per line, short sentences); render the spoken layer to TTS; align: each display token consumes the spoken words of its spoken form and takes the first one start time; line end is the next line start; resolve every reported mismatch before trusting captions.

## Expected artifact

Token script JSON, spoken text, captions.json with per-word display times.

## Check

No caption shows a phonetic spelling and no TTS line reads an acronym literally; aligner prints zero mismatches.

## Failure clue

Phonetic text leaking into captions; acronyms read as words; unresolved alignment mismatches.

## Provenance

heygen-com/hyperframes .claude/skills/changelog-video/references/script-voice.md, lexicon.json, scripts/align-captions.mjs

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:write-one-script-with-display-and-spoken-token-layers provenance names 'heygen com hyperframes'
- uses [JSON](../format/json.md) (`format:json`): method:write-one-script-with-display-and-spoken-token-layers expected_artifact names 'json'

## Linked from

- [Turn a changelog into a video through a visualization registry](turn-a-changelog-into-a-video-through-a-visualization-registry.md) (`method:turn-a-changelog-into-a-video-through-a-visualization-registry`) uses this
