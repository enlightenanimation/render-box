# Edit video from a packed transcript with hard ffmpeg rules

Method · `method:edit-video-from-a-packed-transcript-with-hard-ffmpeg-rules`

Conversational editing: cut candidates come from speech boundaries in a phrase-level transcript, visuals are inspected only at decision points, the plan is confirmed before cutting, and a few correctness rules are never broken.

- Source: https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/SKILL.md
- First published 2026-04-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/browser-use/video-use)
- Also called: ai video editor, ffmpeg cut rules, transcript editing
- 'ai video editor' also names, in rank order: `repo:pireel/pireel`

## When to use

Editing talking heads, tutorials, interviews or montages by conversation with an agent.

## Decide

Audio is primary; all presets are worked examples, only the hard rules are mandatory.

## Inputs

Source clips, a transcript, the user's intent.

## Method

Transcribe and pack phrases; ask, confirm the strategy, then cut; extract each segment and concat losslessly instead of one big filtergraph; add 30 ms audio fades at every segment boundary; burn subtitles last after all overlays; verify the output before showing it.

## Expected artifact

An edited video plus the persisted edit plan.

## Check

Repository tests on caption rendering, fps and orientation; self-review of the output.

## Failure clue

Overlays hiding captions; double-encoded segments; clicks at cuts.

## Provenance

https://github.com/browser-use/video-use (SKILL.md)

## Links

- part of [video-use](../repo/browser-use--video-use.md) (`repo:browser-use/video-use`): method:edit-video-from-a-packed-transcript-with-hard-ffmpeg-rules provenance names 'browser use video use'
