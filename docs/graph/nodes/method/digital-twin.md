# Build a photoreal digital twin that people who know you accept

Method · `method:digital-twin`

Produce stills in your real room, talking clips and cloned-voice lines in gated stages (references, stills, talking drafts, voice), with blind judges and landmark measurements finding faults and the person's own eye deciding.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/digital-twin/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: digital twin, likeness pipeline, voice clone scoring
- 'digital twin' also names, in rank order: `skill:render-box-digital-twin`

## When to use

Creating stills, video and voice of a consenting person that must pass as them.

## Decide

Never a public figure or non-consenting person; references come from the person's own video, never selfies or generated faces; the person is the final judge.

## Inputs

Own videos for face crops, room photos, held-out judge frames, voice recordings.

## Method

Assemble lean and angle reference sets plus held-out frames; generate numbered stills in rounds; draft talking clips and measure them against real speech; iterate the voice against a speaker-similarity scorer; pass each stage gate before the next.

## Expected artifact

Approved stills, talking clips and voice lines with a round log.

## Check

Blind judge ranking, face-landmark measurements against held-out frames, speaker-similarity score, then the person's yes.

## Failure clue

Trusting a blind judge over the person; references polluted by generated faces; working around platform identity checks.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/digital-twin/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:digital-twin provenance names 'mengto skills'

## Linked from

- [Likeness stage gates](../verifier/likeness-stage-gates.md) (`verifier:likeness-stage-gates`) verifies this
