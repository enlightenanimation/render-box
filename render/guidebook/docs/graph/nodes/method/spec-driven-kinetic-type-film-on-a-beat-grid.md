# Make a kinetic-typography film from a spec on a beat grid

Method · `method:spec-driven-kinetic-type-film-on-a-beat-grid`

Write the film as a spec of scene blocks placed on the music's beat grid plus palette, captions and logo; an engine renders a web page where each frame is a pure function of time, so a renderer can seek and average sub-frames for motion blur; generation supplies only music, SFX and key art.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-kinetic-film/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: beat grid motion design, kinetic typography film, launch film from spec

## When to use

A launch film, teaser or promo built around huge type and beat sync.

## Decide

Let code make all motion and words; use generation only for what code cannot make.

## Inputs

Brief, music at a known tempo, palette, caption track, logo, optional key art.

## Method

Generate or pick a music bed at the grid tempo; place blocks on beats in the spec; render the page headless by seeking each frame and averaging sub-frames; mux audio; run the motion gate before delivery.

## Expected artifact

An MP4 plus the spec that regenerates it; a palette change rebrands it.

## Check

Motion floor gate passes; every word on screen equals the spec text.

## Failure clue

Film parks on stills between beats and fails the motion floor.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-kinetic-film/SKILL.md ; assets/examples/

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:spec-driven-kinetic-type-film-on-a-beat-grid provenance names 'scenario labs skills'
- verifies [Kinetic film motion floor gate](../verifier/kinetic-film-motion-floor.md) (`verifier:kinetic-film-motion-floor`): method:spec-driven-kinetic-type-film-on-a-beat-grid check names 'motion floor'
