# Turn a reference video into a builder-ready superprompt

Method · `method:video-to-superprompt`

Locate the video, sample frames and motion section by section, describe layout, typography, colours, transitions, scroll behaviour and 3D, list needed assets, and produce one paste-ready recreation prompt with verified asset paths.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/video-to-superprompt/SKILL.md
- Also called: motion analysis, superprompt, video to prompt

## When to use

A user points to a video and wants a prompt that recreates its design or motion system.

## Decide

Default to one paste-ready prompt unless an article or implementation is asked.

## Inputs

Local or linked reference video.

## Method

Get the file; extract frames at intervals and around transitions; analyse each section; write the prompt in a fixed template (stack, sections, motion, assets); check that every referenced asset exists or is marked as a placeholder.

## Expected artifact

A detailed recreation prompt.

## Check

Asset paths exist; each section in the video has a matching prompt section.

## Failure clue

Generic prompt missing timing details, invented asset URLs.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/video-to-superprompt/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [media.evidence](../op/media.evidence.md) (`op:media.evidence`)
- uses [video.frames](../op/video.frames.md) (`op:video.frames`)
