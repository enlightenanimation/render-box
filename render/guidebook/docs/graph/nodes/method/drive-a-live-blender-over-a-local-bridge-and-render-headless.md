# Drive a live Blender over a local bridge and render headless

Method · `method:drive-a-live-blender-over-a-local-bridge-and-render-headless`

A small listener in the open Blender runs Python sent from a terminal on the main thread, so an agent builds while the person watches; final frames render headless from a saved .blend via a resumable queue.

- Source: https://github.com/mromidev/claude-blender-skills/blob/567116bf3514ce0e469c2cb5cb04fa974fca217a/README.md
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/mromidev/claude-blender-skills)
- Also called: blender live bridge, blender mcp alternative, render queue
- 'render queue' also names, in rank order: `method:free-the-gpus-from-a-model-server-to-batch-render-then-restore-it`

## When to use

An agent builds a Blender film with a person watching the viewport.

## Decide

Build live, render headless; never render inside the live window; work on copies before replaying non-idempotent material passes.

## Inputs

Blender 5.x with the bridge script, numbered build scripts, ffmpeg.

## Method

Run the bridge in Blender's text editor (localhost port); send numbered scripts in order in one session; save; render shots in background Blender from the saved file through a queue that resumes after a crash; benchmark samples and denoise to cut render time; grade and mux sound with ffmpeg.

## Expected artifact

A .blend per stage, rendered frames, a graded film.

## Check

Small test stills beside the storyboard or reference frame after each stage.

## Failure clue

Live-window renders that crash Blender; a rerun that orphans node links.

## Provenance

https://github.com/mromidev/claude-blender-skills (skills/blender-car-film/SKILL.md, skills/blender-film/SKILL.md)

## Links

- part of [claude-blender-skills](../repo/mromidev--claude-blender-skills.md) (`repo:mromidev/claude-blender-skills`): method:drive-a-live-blender-over-a-local-bridge-and-render-headless provenance names 'mromidev claude blender skills'
- requires [blender](../tool/blender.md) (`tool:blender`): method:drive-a-live-blender-over-a-local-bridge-and-render-headless inputs names 'blender'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:drive-a-live-blender-over-a-local-bridge-and-render-headless inputs names 'ffmpeg'
