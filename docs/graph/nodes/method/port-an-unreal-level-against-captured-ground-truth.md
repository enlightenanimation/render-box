# Port an Unreal level against captured ground truth

Method · `method:port-an-unreal-level-against-captured-ground-truth`

Dump the level's actors, materials, lights and post settings, capture fixed views from Unreal both as display PNG and linear radiometric EXR, then port the content (scripts, seeds, material math) and compare per view.

- Source: https://github.com/meshy-dev/threert/blob/127d7a4ab563bf6ea71d372011845701d70b9604/.claude/skills/threert-scene-authoring/references/ue-port.md
- First published 2026-11-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/meshy-dev/ThreeRT)
- Also called: Movie Render Queue capture, UE ground truth, Unreal to three.js

## When to use

An existing Unreal project already has the target look.

## Decide

Aim at Unreal's render of the real level, not of your approximation; port content, not per-feature parity.

## Inputs

Scratch copy of the UE project, chosen views.

## Method

Run a level-dump script headless; capture 4-6 views (eye level, overview, heroes) with particles and crowds hidden: authored exposure PNG for acceptance, fixed EV linear EXR with tone curve and bloom off for radiometry; port generator scripts line by line with the same seeded random; convert cm Z-up to metres Y-up (swap y/z, extra -90 degrees for lights and cameras); turn master materials into material functions keeping parameter names; compare per view.

## Expected artifact

Ported scene plus paired UE/port captures per view.

## Check

Per-view comparison of display PNGs and radiometric EXRs.

## Failure clue

Chasing parity feature by feature that never converges; rain particles compared frame to frame.

## Provenance

github.com/meshy-dev/threert .claude/skills/threert-scene-authoring/references/ue-port.md

## Links

- part of [ThreeRT](../repo/meshy-dev--threert.md) (`repo:meshy-dev/threert`): method:port-an-unreal-level-against-captured-ground-truth provenance names 'meshy dev threert'
- uses [OpenEXR](../format/exr.md) (`format:exr`): method:port-an-unreal-level-against-captured-ground-truth summary names 'exr'
- uses [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`): method:port-an-unreal-level-against-captured-ground-truth summary names 'unreal'
