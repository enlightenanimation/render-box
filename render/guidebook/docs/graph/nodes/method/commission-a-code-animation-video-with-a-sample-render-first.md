# Commission a code-animation video with a sample render first

Method · `method:commission-a-code-animation-video-with-a-sample-render-first`

Prompt an agent for a code-made video by fixing duration, aspect, allowed asset sources and a storyboard, then render the first seconds as a sample to check before the full render.

- Source: https://github.com/athemeroy/awesome-claude-5-5-videos/blob/cf970396622ebe3e0338f5db5678c0614fc99a76/README.md
- First published 2026-09-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/athemeroy/awesome-claude-5-5-videos)
- Also called: code animation prompt, storyboard first, video prompt template

## When to use

Asking a coding agent to make a short animated video.

## Decide

Name what sources are allowed (no external images, generated audio only, etc.) and require a list of what was actually used.

## Inputs

Topic, audience, duration, aspect, allowed assets.

## Method

Request a 6-8 shot storyboard with times, action and captions; one character design and palette; deterministic frames; a 5-second sample render checked for text overflow, continuity and speed; then the full render and a disclosure of materials.

## Expected artifact

A reproducible source file, an mp4 and a materials list.

## Check

Sample render review; disclosure matches files used.

## Failure clue

Full renders before any check; undisclosed tools.

## Provenance

athemeroy/awesome-claude-5-5-videos docs/prompt-playbook.zh-CN.md, prompt-matrix.zh-CN.md

## Links

- part of [awesome-claude-5-5-videos](../repo/athemeroy--awesome-claude-5-5-videos.md) (`repo:athemeroy/awesome-claude-5-5-videos`): method:commission-a-code-animation-video-with-a-sample-render-first provenance names 'athemeroy awesome claude 5 5 videos'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:commission-a-code-animation-video-with-a-sample-render-first expected_artifact names 'mp4'
