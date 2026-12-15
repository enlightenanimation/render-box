# Grow a turntable miniature world as the needle first sweeps it

Method · `method:grow-a-turntable-miniature-world-as-the-needle-first-sweeps-it`

Music short of a miniature world on a spinning record in Three.js: disc and world share one rotation angle, each region unfolds when the needle first sweeps its bearing, and accents are visible causal events timed from onsets.

- Source: https://github.com/rain-dust/paper-vinyl/blob/dde15fae2e0020906c1ea0ae70e1de31609d87df/skills/paper-vinyl/SKILL.md
- First published 2026-11-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/Rain-dust/paper-vinyl)
- Also called: beat sync, music short threejs, record turntable animation, vinyl miniature

## When to use

Producing a short music video built around a rotating record diorama.

## Decide

Fix the hardware; let the scene grow from an empty spinning disc; no people unless asked; one trackable main action per beat.

## Inputs

Audio excerpt with onsets, reference image, Three.js scene.

## Method

Listen and choose a complete phrase under a minute. Start with an empty turning disc; trigger each part's unfold the first time the needle's bearing passes it, supported by what holds it up. Light with fixed world lights so shadows and reflections change as the disc turns. Reverse-plan each accent from onset: anticipation, contact, spread, return. Render four test frames (empty, unfolding, full, worst back side) and a one-phrase test with sound before the full render.

## Expected artifact

MP4 with audio and a portable local project.

## Check

Read back the MP4's audio track, frame rate and contact frames; rerender a frame from an unpacked copy.

## Failure clue

Whole-scene zooms or flashes standing in for beats, needle floating above the groove, static reflections.

## Provenance

rain-dust/paper-vinyl skills/paper-vinyl/SKILL.md

## Links

- part of [paper-vinyl](../repo/rain-dust--paper-vinyl.md) (`repo:rain-dust/paper-vinyl`): method:grow-a-turntable-miniature-world-as-the-needle-first-sweeps-it provenance names 'rain dust paper vinyl'
- requires [three](../tool/three.md) (`tool:three`): method:grow-a-turntable-miniature-world-as-the-needle-first-sweeps-it inputs names 'three'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in rain-dust/paper-vinyl at dde15fae2e00: skills/paper-vinyl/SKILL.md names 'ffmpeg'
