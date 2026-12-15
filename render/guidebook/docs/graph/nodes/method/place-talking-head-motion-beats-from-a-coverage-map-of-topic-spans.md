# Place talking-head motion beats from a coverage map of topic spans

Method · `method:place-talking-head-motion-beats-from-a-coverage-map-of-topic-spans`

Map which seconds already carry graphics, split the transcript into topic spans, and add a full-screen takeover, a lower-third card or nothing per span by what the narration needs.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.agents/skills/hyperframes-video-beats/SKILL.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: lower thirds, retention graphics, video beats
- 'lower thirds' also names, in rank order: `skill:render-box-channel-and-broadcast-package`, `style:motion-graphics/broadcast-package`

## When to use

A long talking-head edit needs paced overlays without covering the speaker needlessly.

## Decide

Add a beat only for a topic, transition, proof point or mental model; a quiet gap alone is not a reason.

## Inputs

Root composition schedule, shared CSS, transcript.

## Method

Build a coverage map from the composition's start and duration entries, extract transcript chunks for uncovered gaps, mark topic spans by narration, choose beat type per span, write copy from the spoken words, time entrances to word times, and validate by rendering the region.

## Expected artifact

Beat schedule entries and their compositions.

## Check

Coverage map has no unplanned gaps over topic changes and no overlapping beats; render check of each new beat.

## Failure clue

Graphics every few seconds regardless of content; cards covering the speaker's face.

## Provenance

nateherkai/hyperframes-student-kit .agents/skills/hyperframes-video-beats/SKILL.md

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:place-talking-head-motion-beats-from-a-coverage-map-of-topic-spans provenance names 'nateherkai hyperframes student kit'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:place-talking-head-motion-beats-from-a-coverage-map-of-topic-spans provenance names 'hyperframes'
