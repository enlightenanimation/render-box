# Code-drawn video where the user picks only the style

Method · `method:code-drawn-video-where-the-user-picks-only-the-style`

Explainers and promos drawn as HTML/CSS/SVG/canvas frames from renderFrame(t), rendered in Chrome, sound synthesized in code, assembled with ffmpeg; the only user choice is one of dozens of named styles.

- Source: https://github.com/bubblebrainbb/bb-video/blob/19e3f6c03d8a59706f4176eac76d891d2d9df555/skills/bb-video/SKILL.md
- First published 2026-10-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/BubbleBrainBB/BB-Video)
- Also called: code-made video, explainer video, renderFrame, style catalogue
- 'explainer video' also names, in rank order: `skill:render-box-explainer`, `repo:vincentsch/explainroo`, `method:author-a-measured-show-reel-from-brief-to-probed-mp4`

## When to use

Someone asks for an explainer or product promo without supplying footage.

## Decide

Style decides look, motion and sound, never content; recommend one from the topic if not named; "another style" redoes the same content.

## Inputs

Topic or product facts, aspect ratio, chosen style.

## Method

Storyboard, write each frame as a pure function of time, render frame by frame headless, synthesize sound in code, mux with ffmpeg.

## Expected artifact

An mp4 (16:9, 9:16 or 1:1) reproducible frame for frame.

## Check

Render any single frame independently and compare with the full render.

## Failure clue

Content changes when the style changes; time-dependent state breaks single-frame renders.

## Provenance

bubblebrainbb/bb-video skills/bb-video/SKILL.md

## Links

- part of [bb-video](../repo/bubblebrainbb--bb-video.md) (`repo:bubblebrainbb/bb-video`): method:code-drawn-video-where-the-user-picks-only-the-style provenance names 'bubblebrainbb bb video'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:code-drawn-video-where-the-user-picks-only-the-style method names 'ffmpeg'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:code-drawn-video-where-the-user-picks-only-the-style expected_artifact names 'mp4'
