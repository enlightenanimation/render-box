# Narrate a code change as a slide video with timed subtitles

Method · `method:narrate-a-code-change-as-a-slide-video-with-timed-subtitles`

Write the walkthrough narration first, then choose the code slide for each moment, synthesize audio, time subtitles with Whisper, and render a 720p MP4 with intro and outro.

- Source: https://github.com/tldraw/tldraw/blob/ae0ca9ff4d5e908db3f8d33508e539414f45b45b/skills/pr-walkthrough/SKILL.md
- First published 2021-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/tldraw/tldraw)
- Also called: PR walkthrough, code video, narrated slides
- 'code video' also names, in rank order: `method:direct-a-ten-second-code-motion-film-from-a-style-signature-prompt`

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

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`): method:narrate-a-code-change-as-a-slide-video-with-timed-subtitles provenance names 'tldraw tldraw'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:narrate-a-code-change-as-a-slide-video-with-timed-subtitles summary names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in tldraw/tldraw at 18a8c5a50b37: skills/pr-walkthrough/SKILL.md names 'ffmpeg'
