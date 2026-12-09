# Cut clips on detected beats with editor beat markers

Method · `method:cut-clips-on-detected-beats-with-editor-beat-markers`

Detect beats locally, cut a clip pool every N beats into an editor draft, and write the editor's native beat markers on the music track so a person can retune.

- Also called: beat sync edit, 卡点, 踩点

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

- part of [easy-jianying](../repo/yeje-cpu--easy-jianying.md) (`repo:yeje-cpu/easy-jianying`)
- uses [JianYing draft](../format/jianying-draft.md) (`format:jianying-draft`)
- uses [JianYing / CapCut](../tool/jianying-capcut.md) (`tool:jianying-capcut`)

## Linked from

- [Splice generated music onto a cut grid from kick-band phase](splice-generated-music-onto-a-cut-grid-from-kick-band-phase.md) (`method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase`) alternative to this
