# Specify a camera move by start, path, stop and invariants

Method · `method:specify-a-camera-move-by-start-path-stop-and-invariants`

Write each shot's camera instruction as four parts so an agent or model executes the move exactly and keeps the subject stable.

- Source: https://github.com/AustinZ21/cinematic-skills/blob/0e5b3fe575740cd022d9ffdec7b7568684c885a5/README.md
- Status: proposed
- First published 2026-11-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/AustinZ21/cinematic-skills)
- Also called: camera move spec, cinematic skills, shot direction
- 'cinematic skills' also names, in rank order: `repo:austinz21/cinematic-skills`

## When to use

Turning a still into a moving shot, or directing any virtual camera from text.

## Decide

Name the start framing, the motion path, the stop framing and what must not change, before choosing an engine or video model.

## Inputs

Still image or 3D scene; the story reason for the shot.

## Method

State why the shot exists; write start pose, path (dolly, orbit, push) with speed, end pose, and invariants such as subject identity and horizon; render in HyperFrames, Blender or a generator; compare.

## Expected artifact

A shot card with four camera fields and the rendered clip.

## Check

First and last frames match the stated start and stop framings; invariant regions stay stable across frames.

## Failure clue

Drift of the subject or a camera that keeps moving past the stated stop means the invariants or stop were not given.

## Provenance

github.com/AustinZ21/cinematic-skills; saved reference

## Links

- implements [cinematic-skills](../repo/austinz21--cinematic-skills.md) (`repo:austinz21/cinematic-skills`): method:specify-a-camera-move-by-start-path-stop-and-invariants provenance names 'austinz21 cinematic skills'
