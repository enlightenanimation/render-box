# Ask a local vision model about a screenshot outside the main context

Method · `method:ask-a-local-vision-model-about-a-screenshot-outside-main-context`

Send a screenshot and a specific question to a local multimodal model by script and read back only its answer, so the main agent's context never holds the image.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/vision/SKILL.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: ollama vision, screenshot check, vision query

## When to use

An agent must check rendered output (blank canvas, overlap, presence) many times.

## Decide

Ask narrow yes/no or describe questions; keep the image out of the main context.

## Inputs

Image file, question, local model server.

## Method

Run the ask script with image and question; parse the text answer; repeat per frame; escalate to direct viewing only when the answer is uncertain.

## Expected artifact

Text answers per image.

## Check

Known-blank and known-filled images get correct answers.

## Failure clue

Vague questions get confident but wrong descriptions.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/vision/SKILL.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:ask-a-local-vision-model-about-a-screenshot-outside-main-context provenance names 'gridaco grida'
