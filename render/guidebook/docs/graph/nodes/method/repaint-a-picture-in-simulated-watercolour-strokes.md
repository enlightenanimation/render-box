# Repaint a picture in simulated watercolour strokes

Method · `method:repaint-a-picture-in-simulated-watercolour-strokes`

Repaint a picture with a stroke simulator on simulated paper (wet bleeds, dried edges, back-runs, granulation, reserved lights) where the source only guides placement and colour, and film the painting stroke by stroke.

- Source: https://github.com/codepawl/creator-generalist/blob/8d0e48ff552a804745e40123d19e9b540df8f40e/plugins/2d-generalist/skills/paint-with-code/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/creator-generalist)
- Also called: painting process video, paintkit, watercolour from code

## When to use

A painterly still or a painting-process video is wanted without an image model or style filter.

## Decide

Classic painter for speed, glazing painter for closer likeness and deeper darks; public-domain or owned sources only.

## Inputs

source picture, target size

## Method

Paint with the CLI at the long-side size; use the glazing painter (about 40 washes) when likeness matters. Film the process to MP4 with the final still. Run several pictures as parallel low-priority processes; expect about 30 s at 1400 px and 8 to 12 min at 4096 px per core.

## Expected artifact

a painted PNG and a stroke-by-stroke MP4

## Check

painting keeps bare paper for highlights; film ends on the delivered still

## Failure clue

copyrighted source artwork; one huge job instead of parallel smaller ones

## Provenance

codepawl/creator-generalist@8d0e48ff55 plugins/2d-generalist/skills/paint-with-code/SKILL.md

## Links

- part of [creator-generalist](../repo/codepawl--creator-generalist.md) (`repo:codepawl/creator-generalist`): method:repaint-a-picture-in-simulated-watercolour-strokes provenance names 'codepawl creator generalist'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in codepawl/creator-generalist at 8d0e48ff552a: plugins/2d-generalist/skills/paint-with-code/SKILL.md names 'ffmpeg'
