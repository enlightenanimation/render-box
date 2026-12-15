# Bring existing video into an editable composition checked frame by frame

Method · `method:bring-existing-video-into-an-editable-composition-checked-frame-by-frame`

Port code animations or reverse a rendered video into an HTML composition at the highest editable level each part allows, recording the level, and compare the render with the original frame by frame.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/skills/remotion-to-hyperframes/SKILL.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: port animation, recreate video, remotion to hyperframes, reverse a video

## When to use

A Remotion, Motion Canvas, Lottie, Three.js or rendered video must become an editable project.

## Decide

Native HTML plus timeline where code allows; embed or wrap a runtime when it does not; fall back to footage for parts that cannot be rebuilt; record which level each part used.

## Inputs

Original source or video file, rights to reuse it.

## Method

Inventory parts; convert each at the highest level; build to the composition contract; render; compare against the original frame by frame and fix drift; keep the result editable.

## Expected artifact

Composition project plus a comparison report against the original.

## Check

Frame comparison against the original within tolerance; project opens and edits in the preview.

## Failure clue

Everything embedded as footage; timing drift found only at the end.

## Provenance

heygen-com/hyperframes skills/remotion-to-hyperframes/SKILL.md, skills/reverse-any-video/SKILL.md

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:bring-existing-video-into-an-editable-composition-checked-frame-by-frame provenance names 'heygen com hyperframes'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in heygen-com/hyperframes at 1fbc45f589b4: skills/remotion-to-hyperframes/scripts/tests/corpusCli.test.mjs names 'ffmpeg'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:bring-existing-video-into-an-editable-composition-checked-frame-by-frame provenance names 'hyperframes'
