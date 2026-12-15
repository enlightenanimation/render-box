# Write a narrated Remotion lesson as a frozen scene array

Method · `method:write-a-narrated-remotion-lesson-as-a-frozen-scene-array`

Author a 60-120 s explainer as one Lesson.tsx exporting a fixed array of 5-8 scenes, each with a voice id and narration; the host voices, captions, compiles and checks frames and layout per scene.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/video_lesson/prompts/en/lesson_writer.yaml
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: narrated explainer video, remotion lesson, scene array, tts captions remotion, video lesson agent

## When to use

A question deserves a narrated step-by-step explainer video rather than a static answer.

## Decide

Open with the question and givens, never the answer; one equation explained in the scene where it appears; finish each derivation inside its scene.

## Inputs

Learner question, verified working, kit components (Scenes, delays), TTS.

## Method

Plan one ordered storyboard; write 2-5 spoken sentences per scene (<25 words each, formulas written as read aloud); size frames from about 2.5 words/s at 30 fps; put visual delays inside the first 70% of the estimate; drive all motion from useCurrentFrame and clamped interpolate; keep 120 px side margins and the bottom 200 px for captions; export the scene array unchanged; host compiles, voices and checks frames and overlaps.

## Expected artifact

Lesson.tsx plus narration list; a 1920x1080 30 fps video with captions.

## Check

Compile passes; each scene has a unique voice id and narration; per-scene overlap check passes; independent arithmetic check of the derivation.

## Failure clue

Timers, CSS animation or Math.random in scenes; visuals finishing after the voice; LaTeX strings in narration.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/agents/video_lesson/prompts/en/lesson_writer.yaml

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:write-a-narrated-remotion-lesson-as-a-frozen-scene-array provenance names 'hkuds deeptutor'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/agents/video_lesson/prompts/en/lesson_writer.yaml names 'react video'
