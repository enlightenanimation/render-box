# Split a script into 8-15 s storyboard paragraphs with 3 s video-prompt lines

Method · `method:split-a-script-into-8-15s-storyboard-paragraphs-with-3s-video-prompt-lines`

Make one storyboard paragraph one video generation: 8-15 s, 2-4 sub-shots in one scene, cut at narrative beats, length set from word count and dialogue speed; then write its video prompt as a header of @-referenced cast and set plus one line per 3 s.

- Source: https://github.com/chatfire-ai/huobao-drama/blob/c624e5b91ea1645ad6fd8737e7167dec4c99d60e/backend/workspace/prompts/storyboard_breaker.en.md
- First published 2026-01-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/chatfire-AI/huobao-drama)
- Also called: @character reference, multi-shot video prompt, storyboard breaker, video prompt per 3 seconds, 分镜拆解
- 'character reference' also names, in rank order: `method:condition-anime-image-generation-on-a-reference-adapter-with-stitched-multi-character-refs`

## When to use

A script is going to be generated as many reference-image-driven video clips.

## Decide

Force a cut at every beat boundary; transitions 8-10 s, narrative 10-15 s, climaxes 12-15 s with slower sub-shots; never cross a scene or flash back inside one paragraph.

## Inputs

Formatted script, entity lists with exact names, the target video model.

## Method

1) Total length = script characters / 500 per minute; paragraphs ~ total / 12 s (+-20%). 2) Each paragraph >= dialogue characters / 4.5 per second + 2 s; overflow moves to the next. 3) Description: per sub-shot, who, action, body detail, expression, then quoted lines. 4) Video prompt: first line lists the cast and scene as @names exactly as stored; then 3 s lines, each sub-shot mapped to 1-2 lines in order, each line = time range, scene ref, shot size and move, character ref with one visible action, dialogue lifted verbatim, light. First line establishes space; later cuts start with cut-to. 5) Save in batches of at most 8, replacing old rows on the first batch.

## Expected artifact

Storyboard rows with duration, bound entity ids, description, atmosphere and a 3 s-sliced video prompt.

## Check

Sum of line ranges equals the paragraph duration; every @name matches the entity list; no dialogue absent from the description.

## Failure clue

Abstract emotion words the model cannot see; invented lines; a paragraph jumping locations; misspelled @names that fail to attach reference images.

## Provenance

https://github.com/chatfire-AI/huobao-drama/tree/c624e5b91ea1645ad6fd8737e7167dec4c99d60e/backend/workspace/prompts/storyboard_breaker.md ; skills/prompt-generator/video-prompt/SKILL.md

## Links

- part of [huobao-drama](../repo/chatfire-ai--huobao-drama.md) (`repo:chatfire-ai/huobao-drama`): method:split-a-script-into-8-15s-storyboard-paragraphs-with-3s-video-prompt-lines provenance names 'chatfire ai huobao drama'

## Linked from

- [Turn a novel into an AI short drama through staged agent tools](turn-a-novel-into-an-ai-short-drama-through-staged-agent-tools.md) (`method:turn-a-novel-into-an-ai-short-drama-through-staged-agent-tools`) uses this
