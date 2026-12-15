# Recut a vertical short with the avatar twin as camera

Method · `method:short-twin-camera`

Replace on-camera scenes with the trained twin below the demo in half, third or full layouts, with separate endings per platform, a free quote from measured audio, and spec checks.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/short-twin-camera/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: twin camera layout

## When to use

A short's on-camera scenes should be redone with the twin.

## Decide

One trained look per short; choose layout per scene.

## Inputs

Short, approved script or voice, twin look id, per-second rate.

## Method

Align words; set section timings; mock the layout; quote from measured audio duration; render up to four slots at once skipping existing outputs; compose; check spec, cover frame and each ending.

## Expected artifact

Shorts with twin camera sections.

## Check

1080x1920, 60 fps, BT.709, under 30 MB, about -14 LUFS, no silence over 1 s.

## Failure clue

Mismatched endings per platform; quote not based on measured audio.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/short-twin-camera/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:short-twin-camera provenance names 'mengto skills'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in mengto/skills at 6f5ed48224e2: agent-skills/video-editing/short-twin-camera/SKILL.md names 'ffmpeg'
