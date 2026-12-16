# Carry units and scale source in every scene measurement

Method · `method:carry-units-and-scale-source-in-every-scene-measurement`

Monocular reconstructions are correct only up to scale; every measurement reply carries units, scale source, provenance and a degraded flag, and says metres only after a known-distance anchor rescales the scene.

- Source: https://github.com/reality-opened/openreality/blob/86f545d1ff1c9191cedc3e85dbae9b65fec29ced/docs/posts/relative-units-are-not-metres.md
- First published 2026-09-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/reality-opened/openreality)
- Also called: measurement envelope, relative units not metres, scale provenance

## When to use

An agent answers distance questions about a scene reconstructed from ordinary video.

## Decide

Report "relative" until anchored; tool layers pass these fields and refusals to the model unchanged.

## Inputs

Scene with measurement routes; an optional anchor (two points and a true distance).

## Method

Return number with units, scale_source, provenance, degraded; anchor tool computes the scale factor from one trusted distance; afterwards replies use metres naming the anchor; never convert or soften in middleware.

## Expected artifact

Measurement replies with explicit unit provenance.

## Check

Before anchoring, no reply says metres; after anchoring, a known length reproduces within tolerance.

## Failure clue

Assistant states "about 1.7 metres" for an unscaled scene.

## Provenance

reality-opened/openreality docs/posts/relative-units-are-not-metres.md; mcp/CLAUDE.md

## Links

- part of [openreality](../repo/reality-opened--openreality.md) (`repo:reality-opened/openreality`): method:carry-units-and-scale-source-in-every-scene-measurement provenance names 'reality opened openreality'
