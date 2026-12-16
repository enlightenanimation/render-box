# Bodycam

Style · `style:security-camera-footage/bodycam`

Chest height, wide and shaky (`video.stabilize` in reverse: add shake), timestamp and unit number top right, 30 fps. Route: footage or render > sandbox.run (shake, fisheye, overlay) > measure.grade. Reference: https://en.wikipedia.org/wiki/Body_worn_video

- Source: docs/index/grid-sublooks.jsonl:268
- Also called: body camera, police bodycam

## Links

- part of [Security camera footage](security-camera-footage.md) (`style:security-camera-footage`): docs/index/grid-sublooks.jsonl:268
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): style:security-camera-footage/bodycam summary names measure.grade
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): style:security-camera-footage/bodycam summary names sandbox.run
- uses [video.stabilize](../op/video.stabilize.md) (`op:video.stabilize`): style:security-camera-footage/bodycam summary names video.stabilize
