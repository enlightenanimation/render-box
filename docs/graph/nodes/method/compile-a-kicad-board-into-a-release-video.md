# Compile a KiCad board into a release video

Method · `method:compile-a-kicad-board-into-a-release-video`

Parse a PCB file into a board model, compile a choreographed timeline from it, draw frames with Canvas2D plus a bloom pass, and render to video formats.

- Source: https://github.com/hridaya423/silkreel/blob/bf3bcecf127717257fabdc6de8034cda871eefea/AGENTS.md
- First published 2026-10-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/hridaya423/silkreel)
- Also called: KiCad animation, PCB video, hardware launch video

## When to use

A hardware project needs a launch video of its circuit board.

## Decide

Derive all motion from the board data (traces, parts, layers); pick a palette and aspect layout.

## Inputs

.kicad_pcb file, film config.

## Method

Ingest to a board model, compile the timeline (trace, plot, montage, glyph scenes), draw frames, post-process, render through a queued API to mp4, gif or alpha formats; probe outputs with ffmpeg metrics.

## Expected artifact

A video of the board in the chosen style.

## Check

ffmpeg probes of duration, format and advisory metrics.

## Failure clue

Parser gaps on unusual board features.

## Provenance

hridaya423/silkreel AGENTS.md

## Links

- part of [silkreel](../repo/hridaya423--silkreel.md) (`repo:hridaya423/silkreel`): method:compile-a-kicad-board-into-a-release-video provenance names 'hridaya423 silkreel'
- uses [KiCad PCB file](../format/kicad-pcb.md) (`format:kicad-pcb`): method:compile-a-kicad-board-into-a-release-video inputs names 'kicad pcb file'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:compile-a-kicad-board-into-a-release-video method names 'mp4'
