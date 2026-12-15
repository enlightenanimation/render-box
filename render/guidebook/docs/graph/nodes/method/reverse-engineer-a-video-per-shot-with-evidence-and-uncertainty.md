# Reverse-engineer a video per shot with evidence and stated uncertainty

Method · `method:reverse-engineer-a-video-per-shot-with-evidence-and-uncertainty`

Classify each shot's underlying picture (filmed, film clip, AI video, avatar, 3D, 2D, stop motion, code template, screen capture, still push, still), list overlays, user assets and sound sources with sync points, and give a remake route per shot, marking anything unproven as to be confirmed with a likelihood.

- Source: https://github.com/juneyaooo/rea-video/blob/a83b78691d7225a7ad6e9afc2fe4fdc2bc5f13de/README.md
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/JuneYaooo/rea-video)
- Also called: how was this made, is it ai, remake plan, shot breakdown, video reverse engineering
- 'video reverse engineering' also names, in rank order: `repo:juneyaooo/rea-video`

## When to use

Someone shares a reference video and asks how it was made or how to remake it.

## Decide

Every conclusion needs evidence; write 'to be confirmed (leaning AI 70%)' rather than invent certainty.

## Inputs

Video file, optional VLM.

## Method

Run deterministic forensics and OCR (cuts, frame rate, compression, text); classify each shot's source and AI edits; mark overlays (subtitle timing, stickers, PIP) and the sounds tied to them; separate embedded real pixels from references needed for AI shots; describe voice, music source, effects and beat alignment; for filmed shots describe framing, lighting and grade; give per-shot remake routes.

## Expected artifact

A per-shot report with a remake plan.

## Check

Labels validated on held-out sets; uncertain items carry their missing evidence.

## Failure clue

Subtitle bands taken for embedded photos, AI music claimed without checking.

## Provenance

JuneYaooo/rea-video skills/rea-video/SKILL.md, rea_video/capabilities/prompting.yaml

## Links

- part of [rea-video](../repo/juneyaooo--rea-video.md) (`repo:juneyaooo/rea-video`): method:reverse-engineer-a-video-per-shot-with-evidence-and-uncertainty provenance names 'juneyaooo rea video'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in juneyaooo/rea-video at a83b78691d72: AGENTS.md names 'ffmpeg'

## Linked from

- [Shot production-type classification accuracy on held-out sets](../verifier/shot-production-type-classification-holdout-accuracy.md) (`verifier:shot-production-type-classification-holdout-accuracy`) verifies this
