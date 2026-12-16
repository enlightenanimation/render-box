# Design a vector avatar as geometry-only JSON

Method · `method:design-a-vector-avatar-as-geometry-only-json`

A model designs a character as one SVG silhouette path plus eye placement in a fixed compact JSON schema; the engine adds colour, gaze, blinking and motion, so the model returns geometry only.

- Source: https://github.com/dominikscholz/open-bot-avatar/blob/e10afe49d46da8ffcc6545f5d6e8ba1de4ea8c5d/skills/generate-avatar/references/system-prompt.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/DominikScholz/open-bot-avatar)
- Also called: avatar json, svg path avatar

## When to use

Generating many small branded bot avatars from free text.

## Decide

Narrow the model's job to geometry; pick the single most iconic object for a role or hobby; explicit details win over defaults.

## Inputs

A description naming a hobby, role or object.

## Method

1) Infer object, view, face-bearing part and proportions. 2) Design path and eyes face first. 3) Check against every rule. 4) Reply with one line of JSON, no prose.

## Expected artifact

One JSON avatar the engine validates and animates.

## Check

Engine validation accepts it; eyes sit on the face part; no extra keys.

## Failure clue

Colours or transforms emitted; extra fields; eyes off the silhouette.

## Provenance

dominikscholz/open-bot-avatar skills/generate-avatar (SKILL.md, references/system-prompt.md)

## Links

- part of [open-bot-avatar](../repo/dominikscholz--open-bot-avatar.md) (`repo:dominikscholz/open-bot-avatar`): method:design-a-vector-avatar-as-geometry-only-json provenance names 'dominikscholz open bot avatar'
- verifies [SVG](../format/svg.md) (`format:svg`): method:design-a-vector-avatar-as-geometry-only-json summary names 'svg'
