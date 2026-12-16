# Record a web page on a virtual clock and stack two recordings

Method · `method:record-a-web-page-on-a-virtual-clock-for-side-by-side-comparison`

Advance the page's time one exact frame at a time so heavy scenes record smoothly, then place two recordings side by side or stacked with labels for A/B review.

- Source: https://github.com/Moh4696/open-3d-skills/blob/abb53d2322de84e18c644c4fb43bbddd2cb6ca7e/skills/frame-capture/SKILL.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moh4696/open-3d-skills)
- Also called: a vs b video, frame exact capture, virtual time recording

## When to use

Making a demo video of an animated page, or comparing two model outputs as video.

## Decide

Virtual clock instead of screen recording whenever the scene cannot hold real-time frame rate.

## Inputs

page URL, duration, fps, optional second page

## Method

Override the page clock; step and capture each frame; encode at 60 fps; for comparisons, record both on the same clock and compose labelled panels.

## Expected artifact

MP4 and comparison MP4

## Check

Frame count equals duration times fps; no duplicated frames.

## Failure clue

Screen recordings that drop frames under load.

## Provenance

https://github.com/Moh4696/open-3d-skills@abb53d2322de skills/frame-capture/SKILL.md

## Links

- alternative to [web.capture](../op/web.capture.md) (`op:web.capture`): web.capture renders HyperFrames pages frame by frame; this skill adds labelled A/B stacking
- part of [Open 3D Skills](../repo/moh4696--open-3d-skills.md) (`repo:moh4696/open-3d-skills`): method:record-a-web-page-on-a-virtual-clock-for-side-by-side-comparison provenance names 'moh4696 open 3d skills'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:record-a-web-page-on-a-virtual-clock-for-side-by-side-comparison expected_artifact names 'mp4'
