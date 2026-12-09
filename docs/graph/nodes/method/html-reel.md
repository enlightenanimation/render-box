# Turn a tweet, page or video into a word-cut 9:16 reel

Method · `method:html-reel`

Read a source's words, media, fonts and colours; pick a structure (promo, showcase, found-this, explainer, before/after); voice with word timestamps; build HTML scenes on one clock; render frames to MP4 checking the safe area every frame; assemble in an editor with cuts on words.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/html-reel/SKILL.md
- Also called: 9:16 short from tweet, html reel, source to reel

## When to use

Someone wants a vertical reel that says what a source says and looks like it.

## Decide

The source's words become the script; verify the voice's words before building on them; every cut lands on a word.

## Inputs

A tweet, landing page, YouTube video or file; cloned voice; reel clock scene engine.

## Method

Read source into a Source.md of exact words and allowed facts; choose structure, shape and layouts; voice with timestamps; transcribe back and compare names and numbers; frame demo video pieces to words; preview locally; render frames with safe-area checks; assemble with captions and camera overlays.

## Expected artifact

A 9:16 MP4 reel with word-timed cuts and captions.

## Check

Per-frame safe-area check during render; transcript of the voice matches the script word by word.

## Failure clue

Facts invented beyond the source; captions drifting from words; text under platform UI.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/html-reel/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`)
- uses [measure.layout](../op/measure.layout.md) (`op:measure.layout`)

## Linked from

- [Per-frame safe-area check for vertical reels](../verifier/reel-safe-area-per-frame.md) (`verifier:reel-safe-area-per-frame`) verifies this
