# Drive 2D puppet head and eye direction from word-span JSON

Method · `method:drive-2d-puppet-head-and-eye-direction-from-word-span-json`

A language model reads the story and returns word-index spans with a direction (left, right, middle) for head and, separately, eyes (camera about 90% of the time); word alignment turns spans into timed puppet poses.

- Source: https://github.com/Automate-Animation/synctoon/blob/c7bb8942a2ecfc81b4d39fa495e611d9a7cb0efb/core/brain_requests/prompts.py
- First published 2024-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/Automate-Animation/synctoon)
- Also called: 2d puppet automation, head eye direction prompt, synctoon
- 'synctoon' also names, in rank order: `repo:automate-animation/synctoon`

## When to use

Automating a talking 2D character's head and gaze from a script and voice track.

## Decide

Separate prompts per body channel, each returning spans over word indices covering the whole text.

## Inputs

Story text; word count; total duration; TTS or voice with word alignment.

## Method

1) Send the text with length and word count. 2) Get JSON spans per channel (head, eyes, body). 3) Validate coverage, no empty list. 4) Align words to audio times. 5) Switch puppet layers at span boundaries.

## Expected artifact

Timed pose tracks per channel and a rendered animation.

## Check

Every word is covered; eyes face camera most of the time.

## Failure clue

Empty or overlapping spans, or over-animated head turns.

## Provenance

https://github.com/Automate-Animation/synctoon/blob/c7bb8942a2ecfc81b4d39fa495e611d9a7cb0efb/core/brain_requests/prompts.py

## Links

- part of [synctoon](../repo/automate-animation--synctoon.md) (`repo:automate-animation/synctoon`): method:drive-2d-puppet-head-and-eye-direction-from-word-span-json provenance names 'automate animation synctoon'
