# Pack generation segments from the whole film timeline

Method · `method:pack-generation-segments-from-the-whole-film-timeline`

Plan video generation by first fixing the whole timeline, then directing, then packing into as few generation segments as possible, each with one structured final prompt.

- Source: https://github.com/saturndec/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/src/lib/creative-skills/skills/video-direction/SKILL.md
- First published 2026-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/waooAI/waoowaoo)
- Also called: segment packing, shot timing, video generation plan

## When to use

A script must be generated as several clips by a video model with per-call duration limits.

## Decide

Never allocate provider durations per beat and sum them; with a fixed total, segment durations must sum exactly.

## Inputs

Source text, confirmed assets, entry state, creative direction, duration intent.

## Method

Derive the timeline from dialogue and actions, design shots and continuity, pack them into minimal segments, write each segment prompt with shots, performance, sound and seams; keep dialogue and on-screen text verbatim.

## Expected artifact

A segment batch whose durations and prompts cover the timeline.

## Check

Sum of segment durations equals the target; no added characters, lines or actions.

## Failure clue

Extra story time invented by style or shot count; paraphrased dialogue.

## Provenance

saturndec/waoowaoo creative-skills/video-direction/SKILL.md

## Links

- part of [waoowaoo](../repo/saturndec--waoowaoo.md) (`repo:saturndec/waoowaoo`): method:pack-generation-segments-from-the-whole-film-timeline provenance names 'saturndec waoowaoo'
