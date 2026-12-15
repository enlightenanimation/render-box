# Cut a long video into topic clips via outline then timestamp prompts

Method · `method:cut-a-long-video-into-topic-clips-via-outline-then-timestamp-prompts`

Turn a long talk into short clips with chained LLM prompts over the transcript: outline topics per chunk, locate each topic's start and end subtitle, score and title the clips, then cluster them into collections, with genre-specific prompt variants.

- Source: https://github.com/zhouxiaoka/autoclip/tree/0fb3958f5f87abd002d90c5cd68804e90acc439d
- First published 2025-07-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/zhouxiaoka/autoclip)
- Also called: podcast clips, shorts from long video, srt topic segmentation, video highlight clipping
- 'shorts from long video' also names, in rank order: `method:make-vertical-reels-from-talking-footage-hook-one-idea-payoff`

## When to use

A lecture, interview or podcast must be cut into self-contained short clips.

## Decide

Pick the prompt set by content genre; enforce minimum and maximum clip length and merge short adjacent topics.

## Inputs

SRT transcript, genre, clip length limits.

## Method

Chunk the transcript. Ask for a topic outline covering the whole chunk with no external facts. For each topic ask for start at its first core sentence and end at its last relevant subtitle, never the chunk end by default. Merge topics under the minimum, split those over the maximum. Generate a recommendation reason and one faithful title per clip, then cluster clips into themed collections. Cut with ffmpeg.

## Expected artifact

Timestamped clips with titles, reasons and collections.

## Check

Eval cases with synthetic SRT assert clip count, duration bounds, non-zero lengths and transcript coverage.

## Failure clue

Clips that end at the chunk boundary, start on small talk, or titles that claim more than the clip says.

## Provenance

zhouxiaoka/autoclip backend/prompt/**, backend/eval/cases

## Links

- part of [AutoClip](../repo/zhouxiaoka--autoclip.md) (`repo:zhouxiaoka/autoclip`): method:cut-a-long-video-into-topic-clips-via-outline-then-timestamp-prompts provenance names 'zhouxiaoka autoclip'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:cut-a-long-video-into-topic-clips-via-outline-then-timestamp-prompts method names 'ffmpeg'

## Linked from

- [Clip plan constraint cases](../verifier/clip-plan-constraint-cases.md) (`verifier:clip-plan-constraint-cases`) verifies this
