# Specify a camera move by start, path, stop and invariants

Method · `method:specify-a-camera-move-by-start-path-stop-and-invariants`

Write each shot's camera instruction as four parts so an agent or model executes the move exactly and keeps the subject stable.

- Status: proposed
- Also called: camera move spec, cinematic skills, shot direction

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

github.com/AustinZ21/cinematic-skills; post:2129923891623510067

## Links

- implements [cinematic-skills](../repo/austinz21--cinematic-skills.md) (`repo:austinz21/cinematic-skills`)
- uses [render-studio-shot-cards](../skill/render-studio-shot-cards.md) (`skill:render-studio-shot-cards`)

## Linked from

- [Direct a Blender camera move from a hero frame with sensor-first lens math](direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math.md) (`method:direct-a-blender-camera-move-from-a-hero-frame-with-sensor-first-lens-math`) alternative to this
