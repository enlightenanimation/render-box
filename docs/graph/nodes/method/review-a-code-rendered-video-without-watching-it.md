# Review a code-rendered video without watching it

Method · `method:review-a-code-rendered-video-without-watching-it`

Check a programmatic video through files an agent can read: scene and audio timeline, a frame sweep for errors, labelled contact strips, full-size key frames and loudness numbers, then a live preview at the changed second for the person.

- Also called: contact strip, fframes, frame inspection, video QA loop

## When to use

Editing a video made from code where full renders are slow and the agent cannot watch.

## Decide

Pick checks that cover the change; preview instead of re-rendering; no test suites for the video itself; avoid template-default slop (beat spam, one motion for everything, static scenes).

## Inputs

The video crate, its media folder.

## Method

List timeline ranges; run the inspect sweep and fix all errors; write a 12-frame strip of the changed scene and read it; dump key frames at full size; analyze audio levels; offer a preview command starting just before the change; on final export confirm size, frame count and audio with ffprobe.

## Expected artifact

A clean inspect, strips per scene, and a rendered mp4 with confirmed stream facts.

## Check

inspect exits 0 at warning level; ffprobe frame count and duration match the timeline.

## Failure clue

Warnings only at a scene start (usually entrances); identical motion on every element.

## Provenance

fframes skills/fframes-video/SKILL.md

## Links

- part of [fframes](../repo/dmtrkovalenko--fframes.md) (`repo:dmtrkovalenko/fframes`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [Skia](../tool/skia.md) (`tool:skia`)
