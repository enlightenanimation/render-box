# Prompt one shot with one idea per short video call

Method · `method:prompt-one-shot-one-idea-per-short-video-call`

Treat text-to-video models as single-shot generators: plan one shot per call within the model's length cap, read model, length and aspect as hard locks, and build longer pieces by composing several short shots on a timeline.

- Source: https://github.com/kadobot/comfyui-h3-continuity-studio/blob/acb407ee6e223e92c61f5e73d703f41c550c6c88/docs/H3-PROMPT-WRITING.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/KadoBOT/ComfyUI-H3-Continuity-Studio)
- Also called: short video prompt, text to video shot

## When to use

Generating product reveals, teasers or loops with a text-to-video model.

## Decide

Keep each call to one subject, one action and one camera move under about 10 s; for an HTML-to-MP4 renderer, treat the brief as a motion card instead of cinematography.

## Inputs

Brief, chosen model, length, aspect.

## Method

1) Read model, length and aspect from project metadata and clamp. 2) Write one shot: subject, action, setting, light, camera move, style. 3) Dispatch one call. 4) For multi-beat stories, plan several shots and assemble them in a timeline tool.

## Expected artifact

One MP4 per call; a timeline for longer pieces.

## Check

Decoded duration and aspect match the locks; each clip shows a single idea.

## Failure clue

Multi-cut narrative crammed into one call; length above the model cap silently truncated.

## Provenance

nexu-io/open-design design-templates/video-shortform/SKILL.md @cfd8c4fa

## Links

- part of [H3 Continuity Studio](../repo/kadobot--comfyui-h3-continuity-studio.md) (`repo:kadobot/comfyui-h3-continuity-studio`): graph-locators.json: definition read in kadobot/comfyui-h3-continuity-studio at acb407ee6e223e92c61f5e73d703f41c550c6c88, docs/H3-PROMPT-WRITING.md
- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:prompt-one-shot-one-idea-per-short-video-call provenance names 'nexu io open design'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:prompt-one-shot-one-idea-per-short-video-call decision names 'mp4'
