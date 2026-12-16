# Cut clips on detected beats with editor beat markers

Method · `method:cut-clips-on-detected-beats-with-editor-beat-markers`

Detect beats locally, cut a clip pool every N beats into an editor draft, and write the editor's native beat markers on the music track so a person can retune.

- Source: https://github.com/yeje-cpu/easy-jianying/blob/181e664ed027b788ba25482518bbe9f3b5f22a92/skills/jyr-beats/SKILL.md
- First published 2026-10-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/YeJe-cpu/easy-jianying)
- Also called: beat sync edit, 卡点, 踩点
- 'beat sync edit' also names, in rank order: `method:remake-a-reference-edit-from-its-measured-blueprint`

## When to use

A music-synced montage from a folder of clips or images.

## Decide

Cut every N beats (2 or 4 for fast songs); switch N if half/double tempo sounds wrong.

## Inputs

Music file; clip folder; N; maximum length; canvas.

## Method

1. Detect BPM and beat times. 2. Cycle clips in filename order, taking different spans of the same clip. 3. Place cuts at every Nth beat. 4. Write native beat markers. 5. Publish the draft.

## Expected artifact

Editor draft with clips on beats and visible beat markers.

## Check

Synthetic metronome 90-150 BPM: tempo error at most 1.5%, beat position median 2 ms, max 5 ms (under one frame).

## Failure clue

Half/double tempo ambiguity on real songs.

## Provenance

YeJe-cpu/easy-jianying skills/jyr-beats

## Links

- part of [easy-jianying](../repo/yeje-cpu--easy-jianying.md) (`repo:yeje-cpu/easy-jianying`): method:cut-clips-on-detected-beats-with-editor-beat-markers provenance names 'yeje cpu easy jianying'
- uses [JianYing / CapCut](../tool/jianying-capcut.md) (`tool:jianying-capcut`): method:cut-clips-on-detected-beats-with-editor-beat-markers provenance names 'jianying'

## Linked from

- [Splice generated music onto a cut grid from kick-band phase](splice-generated-music-onto-a-cut-grid-from-kick-band-phase.md) (`method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase`) alternative to this
