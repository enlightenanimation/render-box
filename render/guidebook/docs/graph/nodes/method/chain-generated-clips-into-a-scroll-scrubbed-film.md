# Chain generated clips into a scroll-scrubbed film

Method · `method:chain-generated-clips-into-a-scroll-scrubbed-film`

Write beats, make every keyframe first in one style, generate each leg between shared start/end frames, join into a seek-friendly sequence, and score every seam.

- Source: https://github.com/Moh4696/open-3d-skills/blob/abb53d2322de84e18c644c4fb43bbddd2cb6ca7e/skills/scroll-film/SKILL.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moh4696/open-3d-skills)
- Also called: apple style scroll, scroll video, scrollytelling film

## When to use

A page should play a camera move or fly-through as the visitor scrolls.

## Decide

Frame sequences vs scrub-ready video by loading budget; holds where text is read; a reduced-motion version.

## Inputs

beats, keyframe stills, start/end-frame video model

## Method

Four to seven beats; generate all keyframes with one model and style reference and review side by side; generate legs where each end frame is the next start; join to numbered WebP or an all-intra MP4; run the seam scorer and fail on jumps; pin the canvas and map progress to frames with holds.

## Expected artifact

frame sequence or seekable MP4 plus manifest

## Check

Seam scores under threshold; scrubbing smooth on phone and desktop.

## Failure clue

A visible jump at a join; long GOP video stuttering on seek.

## Provenance

https://github.com/Moh4696/open-3d-skills@abb53d2322de skills/scroll-film/SKILL.md

## Links

- part of [Open 3D Skills](../repo/moh4696--open-3d-skills.md) (`repo:moh4696/open-3d-skills`): method:chain-generated-clips-into-a-scroll-scrubbed-film provenance names 'moh4696 open 3d skills'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:chain-generated-clips-into-a-scroll-scrubbed-film method names 'mp4'
- uses [WebP](../format/webp.md) (`format:webp`): method:chain-generated-clips-into-a-scroll-scrubbed-film method names 'webp'
