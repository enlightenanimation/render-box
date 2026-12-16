# Render agent media as immutable snapshot jobs, draft first

Method · `method:render-agent-media-as-immutable-snapshot-jobs-draft-first`

A render job snapshots one scene revision and runs apart from later edits; start with a small draft still, poll status at the job's own estimate, read the fallbacks report and actual size, then release the files.

- Source: https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/skills/render-crucible-media/SKILL.md
- First published 2026-10-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/crucible)
- Also called: draft render, immutable render snapshot, render job

## When to use

An agent needs stills, passes or an MP4 from a live scene.

## Decide

Smallest output that meets the need first: draft still before video, 2 s slice before the full film.

## Inputs

Scene session and revision; job directory; FFmpeg for MP4.

## Method

1) Look and inspect for the revision. 2) Submit with expectedRevision and draft settings; note the time and memory estimate. 3) Wait about the estimate, then poll every 5-10 s. 4) Read result: paths, real width and height, backend, seconds, fallbacks. 5) Keep what you need and release the job.

## Expected artifact

PNG stills, passes or MP4 with a result record and hashes.

## Check

Reported dimensions and backend match the request; fallbacks list is empty or explained.

## Failure clue

Assuming the requested size ran when memory limits lowered it.

## Provenance

https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/skills/render-crucible-media/SKILL.md

## Links

- part of [67.js](../repo/codepawl--67.js.md) (`repo:codepawl/67.js`): read in codepawl/67.js at 182149234eda: skills/render-crucible-media/evals/depth-pass-still.json
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:render-agent-media-as-immutable-snapshot-jobs-draft-first inputs names 'ffmpeg'
