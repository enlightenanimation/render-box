# Code-drawn video where the user picks only the style

Method · `method:code-drawn-video-where-the-user-picks-only-the-style`

Explainers and promos drawn as HTML/CSS/SVG/canvas frames from renderFrame(t), rendered in Chrome, sound synthesized in code, assembled with ffmpeg; the only user choice is one of dozens of named styles.

- Source: https://github.com/bubblebrainbb/bb-video
- Also called: code-made video, explainer video, renderFrame, style catalogue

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

- part of [bb-video](../repo/bubblebrainbb--bb-video.md) (`repo:bubblebrainbb/bb-video`)
- requires [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
