# Render a commercial launch film from deterministic Canvas and WebGL code with one style pack

Method · `method:render-a-commercial-film-from-deterministic-canvas-and-webgl-code`

Choose one aesthetic style pack and read only it, write the film as HTML5 Canvas 2D and WebGL2 shader scenes driven by time, synthesise foley in Python, capture frames through Chromium's DevTools protocol at 1080p60 and mux with FFmpeg.

- Source: https://github.com/WoYun520/codefilm-studio/blob/f290796b241972ab5b4080aa22c678b943c5bc2a/SKILL.md
- First published 2026-12-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/WoYun520/codefilm-studio)
- Also called: code-generated ad, codefilm, style packs, webgl launch video

## When to use

A 30-40 second product or brand film is needed with no video model, no Blender and no stock footage.

## Decide

Load a single style pack (progressive disclosure); combine packs only for an explicit hybrid.

## Inputs

Brief, chosen style pack, brand assets.

## Method

1) Select a pack. 2) Read its style file, reference HTML and scripts plus the craft and audio rules. 3) Write deterministic scenes. 4) Generate foley procedurally. 5) Capture frames headless via CDP. 6) Encode and mux masters.

## Expected artifact

A 1920x1080 60 fps MP4 master with sound.

## Check

Frame-exact rerender gives identical frames; audio cues land on cuts.

## Failure clue

Reading every style pack at once; time taken from the wall clock instead of the frame index.

## Provenance

WoYun520/codefilm-studio SKILL.md

## Links

- part of [codefilm-studio](../repo/woyun520--codefilm-studio.md) (`repo:woyun520/codefilm-studio`): method:render-a-commercial-film-from-deterministic-canvas-and-webgl-code provenance names 'woyun520 codefilm studio'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:render-a-commercial-film-from-deterministic-canvas-and-webgl-code expected_artifact names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:render-a-commercial-film-from-deterministic-canvas-and-webgl-code summary names 'ffmpeg'
