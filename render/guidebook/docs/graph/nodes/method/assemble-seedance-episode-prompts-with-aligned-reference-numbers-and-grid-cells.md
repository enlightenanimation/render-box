# Assemble Seedance episode prompts with aligned reference numbers and grid cells

Method · `method:assemble-seedance-episode-prompts-with-aligned-reference-numbers-and-grid-cells`

Generate character sheet, grid storyboard and video prompts from series and episode JSON so reference image numbers, storyboard cell count and seconds per cell always agree with the cast and shot list.

- Source: https://github.com/10291124jcjc-dotcom/ai-anime-series/blob/b750b5a8f8c7a8d5bc8ed47de22f6e84fa99fe6b/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/10291124jcjc-dotcom/ai-anime-series)
- Also called: AI anime series, Jimeng canvas, Seedance prompt, grid storyboard
- 'ai anime series' also names, in rank order: `repo:10291124jcjc-dotcom/ai-anime-series`
- 'seedance prompt' also names, in rank order: `method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state`, `method:compose-a-video-prompt-from-character-images-and-a-scene-archetype-profile`

## When to use

A recurring cast of characters gets new short wordless episodes on a reference-image video model.

## Decide

Fixed reference order (cast in order, group characters, scene sheet, storyboard last); grid size follows shot count.

## Inputs

series.json (characters, scenes), episode.json (theme, shots, length).

## Method

Write one sheet prompt per character (turnaround, expressions, poses, silhouette). Write the episode script as wordless action beats sized to 15 s, 30 s or 1 min. Generate a grid storyboard prompt whose cells match the shots, then a video prompt that cites each reference by number, uses the storyboard only for shot design and timing, and states per-cell seconds. Regenerate single panels or patch shot ranges when one fails, and log what was shot.

## Expected artifact

Copy-ready prompts for sheets, storyboard and video per episode.

## Check

Reference numbers in the video prompt match the attached images; cell count equals shot count.

## Failure clue

Model pastes storyboard panels into the video; a character drifts because its sheet number shifted.

## Provenance

10291124jcjc-dotcom/ai-anime-series SKILL.md, docs/03-prompts.md, scripts/make_prompts.py

## Links

- part of [ai-anime-series](../repo/10291124jcjc-dotcom--ai-anime-series.md) (`repo:10291124jcjc-dotcom/ai-anime-series`): method:assemble-seedance-episode-prompts-with-aligned-reference-numbers-and-grid-cells provenance names '10291124jcjc dotcom ai anime series'
- uses [Seedance (ByteDance video model)](../model/seedance.md) (`model:seedance`): read in 10291124jcjc-dotcom/ai-anime-series at b750b5a8f8c7: docs/04-jimeng-canvas.md names 'seedance 2 5'
