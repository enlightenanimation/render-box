# Record deterministic simulation video by frame index, offscreen

Method · `method:record-deterministic-simulation-video-by-frame-index-offscreen`

A recorder advances a held simulation by explicit 1/fps steps, names output frames by index rather than wall-clock, waits for causal preparation before readback, keeps renderer settings fixed for the take, and exits on its own after N frames in a windowless offscreen run.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/record-video/SKILL.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: deterministic capture, frame stepping, offline recording, windowless render

## When to use

A simulation or tutorial must be recorded reproducibly on a headless machine, independent of machine speed.

## Decide

Drive time by step requests, not real time; refuse to emit frames from unsupported scenes rather than producing partial output.

## Inputs

Simulator binary, scene, fps, frame count, quality preset, optional path-tracer sample count.

## Method

Launch with an API port, offscreen mode, a quality preset, an output path, fps and frame count. The recorder supplies 1/fps per frame and steps the held simulation; it waits for material and causal-preparation holds to clear before reading each image back. For a path tracer, hold each state for its sample count. Keep renderer settings fixed. On an unsupported scene report failure with no images and a non-zero exit.

## Expected artifact

An mp4 or numbered PNG sequence plus frame and tick receipts.

## Check

Frame/tick receipts and capture sample counts match the request; raw frames are inspected, not just fps.

## Failure clue

A take whose frame count depends on machine speed, or an exit code of 0 with no images.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/record-video/SKILL.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:record-deterministic-simulation-video-by-frame-index-offscreen provenance names 'luncosim lunco sim'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:record-deterministic-simulation-video-by-frame-index-offscreen expected_artifact names 'mp4'
- uses [PNG](../format/png.md) (`format:png`): method:record-deterministic-simulation-video-by-frame-index-offscreen expected_artifact names 'png'
