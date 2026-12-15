# Produce a Blender story video in cost-increasing stages with verified delivery

Method · `method:staged-blender-story-video-with-verified-delivery`

Lock style and storyboard as JSON, build scenes in Blender Python, render frames under a resumable supervisor, validate every frame, encode and edit, and finish only with a delivery report binding probe results and SHA-256.

- Source: https://github.com/yoruuuchan/create-blender-story-video/blob/ac5a9d56f147cf449df5028e7da1a51a6e624f2d/README.md
- First published 2026-07-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/yoruuuchan/create-blender-story-video)
- Also called: blender story video, delivery report, resumable render supervisor

## When to use

Turning a one-line idea or reference into a finished 3D short with long renders.

## Decide

State lives in files, not chat; a screenshot or a vision judge alone never proves a scene; render-complete is not delivery-complete.

## Inputs

Idea or references, mode (autonomous, co-create, reference rebuild), delivery spec (default 9:16 2160x3840 30 fps H.265 Rec.709).

## Method

1. Brief and style lock. 2. Storyboard JSON. 3. Reference images. 4. Blender build and camera with checkpoints. 5. Supervised frame render with atomic commits. 6. Full decode check of frames. 7. Encode shots and final with colour conversion. 8. Edit. 9. Probe and hash into a delivery report.

## Expected artifact

final.mp4 plus delivery-report.json.

## Check

Delivery report matches storyboard spec and the file hash.

## Failure clue

Resumed render overwrites frames: supervisor allowed a second instance.

## Provenance

yoruuuchan/create-blender-story-video skills/create-blender-story-video/SKILL.md

## Links

- part of [create-blender-story-video](../repo/yoruuuchan--create-blender-story-video.md) (`repo:yoruuuchan/create-blender-story-video`): method:staged-blender-story-video-with-verified-delivery provenance names 'yoruuuchan create blender story video'
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): read in yoruuuchan/create-blender-story-video at ac5a9d56f147: README.md names 'blender', which op:blender.render runs (tool:blender)
- uses [blender](../tool/blender.md) (`tool:blender`): method:staged-blender-story-video-with-verified-delivery summary names 'blender'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in yoruuuchan/create-blender-story-video at ac5a9d56f147: README.md names 'ffmpeg'
