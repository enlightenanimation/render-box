# Review generated footage only from observed evidence

Method · `method:review-generated-footage-only-from-observed-evidence`

Judge a generated clip from what the provided stills, sampled frames and audio actually show, at the resolution of that evidence, and separate observation, source fact and proposed fix.

- Source: https://github.com/forget-c/jellyfish/blob/f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff/backend/app/assistant_skills/footage-review/SKILL.md
- First published 2026-03-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Forget-C/Jellyfish)
- Also called: dailies review, evidence-bound review, footage review, generated video critique

## When to use

A generated shot or two candidate results need critique.

## Decide

Stills support composition and light only; continuity needs sequences; sync claims need matching audio and frames; anything between samples stays uncertain.

## Inputs

Clip stills or frame samples with times, audio for the same span, the user's chosen angle of critique.

## Method

Review from the requested angle; when comparing, cite clip id and time for each point; describe concrete changes (prop moved across the cut, push-in reveals too early); state unreadable parts and the next check; give one directly testable fix with its trade-off, possibly as a candidate prompt; reviewing never authorises a regeneration.

## Expected artifact

A review note with evidence-cited points and one proposed change.

## Check

Every claim maps to a timestamp in the provided evidence.

## Failure clue

Claims about sync from stills, conclusions about frames between samples, silent regeneration.

## Provenance

forget-c/jellyfish backend/app/assistant_skills/footage-review/SKILL.md

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`): method:review-generated-footage-only-from-observed-evidence provenance names 'forget c jellyfish'
