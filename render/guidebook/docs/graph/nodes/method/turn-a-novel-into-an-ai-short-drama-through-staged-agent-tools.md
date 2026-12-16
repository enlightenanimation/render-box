# Turn a novel into an AI short drama through staged agent tools

Method · `method:turn-a-novel-into-an-ai-short-drama-through-staged-agent-tools`

Chain tool-only agents: rewrite chapters into a formatted script, extract characters, scenes and props with deduplication against the project, generate reference images, break the script into storyboard paragraphs with video prompts, generate clips and join them with FFmpeg.

- Source: https://github.com/chatfire-ai/huobao-drama/blob/c624e5b91ea1645ad6fd8737e7167dec4c99d60e/README.md
- First published 2026-01-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/chatfire-AI/huobao-drama)
- Also called: AI 短剧, character scene prop extraction, novel to script, short drama pipeline, 漫剧
- 'ai' also names, in rank order: `repo:nvidia/physicsnemo`, `repo:underleveledbuilder/awesome-short-drama-skills`

## When to use

A serial story must become many short generated video episodes with consistent characters and places.

## Decide

Each stage reads and writes only through tools and outputs no prose; a prop is extracted only if it drives the plot and recurs on screen.

## Inputs

Novel chapters, the project's existing characters, scenes and props, a chosen image and video model.

## Method

1) Script rewriter: scene header (number, interior/exterior, place, time), action paragraphs without camera words, dialogue as name (state): line, 30-60 s per scene; save via tool. 2) Extractor: read script and existing entities; merge characters by name, scenes by place plus time; admit a prop only if removing it breaks the plot and it is not an everyday item. 3) Prompt generator writes reference-image prompts per entity. 4) Storyboard breaker splits into paragraphs with video prompts. 5) Generate images, then clips, then join.

## Expected artifact

Per-episode script, deduplicated entity tables with anchor images, storyboard rows with video prompts, final MP4.

## Check

No duplicate character or scene rows across episodes; every storyboard reference resolves to an entity.

## Failure clue

Agents narrate plans instead of calling tools; props list fills with phones and cups; a returning location re-created under a new name.

## Provenance

https://github.com/chatfire-AI/huobao-drama/tree/c624e5b91ea1645ad6fd8737e7167dec4c99d60e/backend/workspace/prompts/ ; backend/workspace/skills/

## Links

- part of [huobao-drama](../repo/chatfire-ai--huobao-drama.md) (`repo:chatfire-ai/huobao-drama`): method:turn-a-novel-into-an-ai-short-drama-through-staged-agent-tools provenance names 'chatfire ai huobao drama'
- uses [Generate reference anchors: character sheet, empty scene plate, white prop still](generate-reference-anchors-character-sheet-empty-scene-plate-white-prop-still.md) (`method:generate-reference-anchors-character-sheet-empty-scene-plate-white-prop-still`): read in chatfire-ai/huobao-drama at c624e5b91ea1: CLAUDE.md
- uses [Split a script into 8-15 s storyboard paragraphs with 3 s video-prompt lines](split-a-script-into-8-15s-storyboard-paragraphs-with-3s-video-prompt-lines.md) (`method:split-a-script-into-8-15s-storyboard-paragraphs-with-3s-video-prompt-lines`): method:turn-a-novel-into-an-ai-short-drama-through-staged-agent-tools method names 'storyboard breaker'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:turn-a-novel-into-an-ai-short-drama-through-staged-agent-tools summary names 'ffmpeg'
