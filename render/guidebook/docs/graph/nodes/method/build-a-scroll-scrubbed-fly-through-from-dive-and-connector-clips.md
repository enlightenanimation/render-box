# Build a scroll-scrubbed fly-through from dive and connector clips

Method · `method:build-a-scroll-scrubbed-fly-through-from-dive-and-connector-clips`

Make a landing page where scroll drives a camera through generated scenes: N stills with one byte-identical style preamble, N dive-in clips and N-1 connector clips between consecutive scenes, then a scrub engine that maps scroll to video time.

- Source: https://github.com/oso95/scroll-world/blob/71cc36d3bb150248ae36a2c552f9cbf88802a79c/README.md
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/oso95/scroll-world)
- Also called: scroll video landing page, scroll world
- 'scroll world' also names, in rank order: `repo:oso95/scroll-world`, `method:build-threejs-scroll-worlds`

## When to use

A brand wants a continuous 'fly through our world' hero page.

## Decide

Generate stills first with a fixed style preamble; connect scenes with first/last-frame clips so there are no cuts; render a native portrait chain for mobile if asked.

## Inputs

Brand palette, sections with copy, camera style, video tier.

## Method

Intake checklist; scene stills; dive clips from each still; connector clips using the last frame of one and first of the next; encode for scrubbing; wire scroll position to playback time; QA continuity at joins.

## Expected artifact

A scroll-scrubbed page with one continuous camera flight.

## Check

Scrub across each join and compare last and first frames for jumps.

## Failure clue

Style drift between scenes when the preamble text changes.

## Provenance

https://github.com/oso95/scroll-world skills/scroll-world/SKILL.md

## Links

- part of [scroll-world](../repo/oso95--scroll-world.md) (`repo:oso95/scroll-world`): method:build-a-scroll-scrubbed-fly-through-from-dive-and-connector-clips provenance names 'oso95 scroll world'

## Linked from

- [Turn a long story into a scroll-driven page with one renderer](turn-a-long-story-into-a-scroll-driven-page-with-one-renderer.md) (`method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer`) uses this
