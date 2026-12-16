# Cut several camera shots over one shared blocking timeline

Method · `method:cut-several-camera-shots-over-one-shared-blocking-timeline`

In a previs scene, keep one character blocking and action timeline and define shots only as camera angle plus duration in sequence, so switching shots never replays the action.

- Source: https://github.com/wangjiake666/dkyj-director/blob/092e3aad45543f36252bcf4bfa5976a5856b08ad/docs/scene-shots.md
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/wangjiake666/dkyj-director)
- Also called: coverage, multi-camera previs, scene shots, shot list over one take

## When to use

A blocked previs scene needs coverage from several angles cut together.

## Decide

Shots share the scene clock: each shot starts where the previous ended; total shot length cannot exceed the scene.

## Inputs

One recorded scene with character keyframes; chosen camera angles and durations.

## Method

Find an angle, add it as a shot with a name and duration (static by default, optionally reusing the recorded camera move at original frame numbers); repeat; preview the whole scene continuously; export shot view and top view sharing the same cut points, plus a shot JSON with durations and cameras.

## Expected artifact

A cut previs video and a shot JSON aligned to the single action timeline.

## Check

Sum of shot durations ≤ scene length; character keyframes unchanged after adding shots; top view cuts match shot view cuts.

## Failure clue

Action restarting at each cut, shots exceeding the scene, moved cameras retimed by accident.

## Provenance

wangjiake666/dkyj-director docs/scene-shots.md

## Links

- part of [dkyj-director](../repo/wangjiake666--dkyj-director.md) (`repo:wangjiake666/dkyj-director`): method:cut-several-camera-shots-over-one-shared-blocking-timeline provenance names 'wangjiake666 dkyj director'
- uses [previs.render](../op/previs.render.md) (`op:previs.render`): read in wangjiake666/dkyj-director at 092e3aad4554: docs/licensing.md names 'blender', which op:previs.render runs (tool:blender)
- uses [blender](../tool/blender.md) (`tool:blender`): read in wangjiake666/dkyj-director at 092e3aad4554: docs/licensing.md names 'blender'
