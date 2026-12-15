# Direct shots with explicit camera instructions, not adjectives

Method · `method:direct-shots-with-explicit-camera-instructions-not-adjectives`

Replace words like cinematic with executable shot specs: where the viewer stands, one main camera move, where it starts, stops and holds, what never changes, and why the shot exists; check prompts against a failure list.

- Source: https://github.com/austinz21/cinematic-skills/blob/0e5b3fe575740cd022d9ffdec7b7568684c885a5/skills/shot-director/SKILL.md
- Licence: MIT
- First published 2026-11-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/AustinZ21/cinematic-skills)
- Also called: camera language, shot director, video prompt camera

## When to use

Planning, prompting or critiquing any shot for AI video or code-rendered video.

## Decide

Choose moves by feeling and scene task; one main move per shot.

## Inputs

Story beat, feeling, scene task.

## Method

1) State the purpose. 2) Viewer position and lens. 3) One move with start, end and holds. 4) Invariants. 5) Screen direction and scale across cuts. 6) Check the failure list.

## Expected artifact

Shot specs or prompts per shot.

## Check

Each prompt names a single move and its end state; continuity of screen direction holds across cuts.

## Failure clue

Two competing moves in one prompt; adjectives with no camera instruction.

## Provenance

austinz21/cinematic-skills skills/shot-director/SKILL.md

## Links

- alternative to [Rewrite short video prompts general to specific with standard camera terms](rewrite-short-video-prompts-general-to-specific-with-standard-camera-terms.md) (`method:rewrite-short-video-prompts-general-to-specific-with-standard-camera-terms`): adds purpose, holds and time-space direction to camera terms
- part of [cinematic-skills](../repo/austinz21--cinematic-skills.md) (`repo:austinz21/cinematic-skills`): method:direct-shots-with-explicit-camera-instructions-not-adjectives provenance names 'austinz21 cinematic skills'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT

## Linked from

- [Turn stills into film with depth-parallax shots](turn-stills-into-film-with-depth-parallax-shots.md) (`method:turn-stills-into-film-with-depth-parallax-shots`) uses this
