# Filter speech transcripts into live-commentary training pairs without leaking the answer

Method · `method:filter-asr-into-commentary-training-queries-without-leaking-answers`

A model keeps clips whose ASR is real-time commentary on the picture and writes a generic query in that style that names none of the transcript's content.

- Source: https://github.com/showlab/livecc/blob/fdaa91e08861f72ece8166cb6571ed2f7fbac671/data/production/make_prompt.py
- First published 2025-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/showlab/livecc)
- Also called: asr filtering, streaming video llm data, video commentary dataset

## When to use

Building training data for a model that comments on video as it plays, from web video with speech.

## Decide

Keep only clips whose speech describes the picture in real time; generate prompts that cannot leak the ground truth.

## Inputs

Word-timed ASR per clip.

## Method

Join ASR words; ask the yes/no conditions with a JSON answer; for YES keep the generic query; batch in chunks with retries.

## Expected artifact

Clip, query and timed commentary triples.

## Check

Sampled queries contain no transcript nouns; rejected clips are anecdotes or chats.

## Failure clue

Queries that paraphrase the answer; conversations admitted as commentary.

## Provenance

showlab/livecc data/production/make_prompt.py

## Links

- part of [LiveCC](../repo/showlab--livecc.md) (`repo:showlab/livecc`): method:filter-asr-into-commentary-training-queries-without-leaking-answers provenance names 'showlab livecc'
