# Split a long V2V edit at seams with per-part interval clocks

Method · `method:split-a-long-v2v-realisation-at-a-seam-and-submit-each-part-whole`

When a video-edit model caps clip length, cut the clay clip at a seam, submit each part with its own source interval and local clock, and keep a record of the exact text submitted per part.

- Source: https://github.com/PrevisWorld/PrevisWorld/blob/af2eab3a96323b21496e72285002ad608291afa0/data/v2v/prompts/previsworld_v2c_L3_020/wan2_7_videoedit.txt
- First published 2026-12-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/PrevisWorld/PrevisWorld)
- Also called: long video edit, seam split, seam split v2v, segment v2v, segmented video edit, wan 2.7 video edit long clip

## When to use

The clay shot is longer than the video-edit model accepts in one call (e.g. a 12-15 s shot against a 10 s limit).

## Decide

Cut at a fixed seam second; repeat the full authority preamble and look sections in every part rather than referring back.

## Inputs

Clay clip, seam time(s), shared appearance text.

## Method

1) Choose seam(s) under the model limit. 2) For each part state its interval in whole-film seconds and that its local clock starts at zero. 3) Re-state the authority rules and the look text in each part, trimmed to entities visible in that part. 4) Store the verbatim per-part submission with a header naming full length and seam positions. 5) Concatenate outputs at the seams.

## Expected artifact

N part clips plus a per-part prompt log that reproduces each submission exactly.

## Check

Joined clip duration equals the film; identities, colours and light match across the seam frame; logged text equals what was sent.

## Failure clue

Identity or wardrobe drift at the seam; a part re-staging events from the other part; prompt log that paraphrases instead of storing the sent bytes.

## Provenance

https://github.com/PrevisWorld/PrevisWorld/tree/af2eab3a96323b21496e72285002ad608291afa0/data/v2v/prompts (wan2_7_videoedit.txt per shot)

## Links

- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`): method:split-a-long-v2v-realisation-at-a-seam-and-submit-each-part-whole provenance names 'previsworld previsworld'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in artemnovitckii/claude-animation-skills at 53f914f7c694: skills/breakdown/SKILL.md names 'ffmpeg'
