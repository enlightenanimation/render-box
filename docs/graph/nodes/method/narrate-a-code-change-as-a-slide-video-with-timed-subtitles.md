# Narrate a code change as a slide video with timed subtitles

Method · `method:narrate-a-code-change-as-a-slide-video-with-timed-subtitles`

Write the walkthrough narration first, then choose the code slide for each moment, synthesize audio, time subtitles with Whisper, and render a 720p MP4 with intro and outro.

- Source: repo:tldraw/tldraw
- Also called: PR walkthrough, code video, narrated slides

## When to use

A pull request needs a walkthrough video like an author's screen recording.

## Decide

Narration drives the visuals; default visual is the relevant diff or source, text slides only for transitions.

## Inputs

PR diff and description (generated files filtered out), TTS voice.

## Method

Read commits and diff; skip generated files; write continuous narration in a logical order explaining why; map each passage to a code or diff slide; synthesize audio per segment; transcribe with Whisper to time subtitles; render 1280x720 30 fps with standard intro/outro.

## Expected artifact

out/pr-<n>-walkthrough.mp4 with narration and subtitles.

## Check

Watch: the code on screen matches the sentence being spoken; subtitles align with audio.

## Failure clue

Slides drifting from narration, generated files featured, file-order walkthroughs without reasoning.

## Provenance

repo:tldraw/tldraw skills/pr-walkthrough/SKILL.md

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
